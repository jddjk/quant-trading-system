"""Macro / leveraged-ETF rotation: features, walk-forward ML, baselines, early-vs-late study.

    python -m qts.macro_letf.research            -> reports/MACRO_LETF.md (+ csv / png in reports/macro_letf/)

All decisions use information up to the close of day t; trades fill at the close of t+1 (one-day delay, roughly
the next 10:30 New York order) and pay commission + spread on the traded amount.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .data import INVERSE, SLEEVES, build

H = 21                     # forecast / holding horizon (trading days)
REBAL = 5                  # weekly decisions
FEE = 0.0025 + 0.0005      # Toss commission + half-spread, per side
DEV_END = "2018-12-31"     # development period; 2019-> is the holdout


# ----------------------------------------------------------------------------- features
def macro_features(m: pd.DataFrame, px: pd.DataFrame) -> pd.DataFrame:
    f = fred_features(m).reindex(px.index, method="ffill")
    vix = px["^VIX"].ffill()
    f["vix"] = vix
    f["vix_rel"] = vix / vix.rolling(252, min_periods=120).median()
    f["dollar_63"] = px["DX-Y.NYB"].ffill().pct_change(63)
    f["oil_63"] = px["CL=F"].ffill().pct_change(63)
    f["copper_gold_63"] = (px["HG=F"] / px["GC=F"]).ffill().pct_change(63)
    return f


def fred_features(m: pd.DataFrame) -> pd.DataFrame:
    """Macro features from FRED only (calendar-day index, publication delays already applied)."""
    f = pd.DataFrame(index=m.index)
    d63 = lambda s: s - s.shift(63)                                   # noqa: E731
    f["curve_3m"] = m["T10Y3M"]
    f["curve_3m_chg"] = d63(m["T10Y3M"])
    f["y10_chg"] = d63(m["DGS10"])
    f["y2_chg"] = d63(m["DGS2"])
    f["real10_chg"] = d63(m["DFII10"])
    f["breakeven_chg"] = d63(m["T10YIE"])
    f["fed_chg"] = m["DFF"] - m["DFF"].shift(126)
    f["credit"] = m["BAA10Y"]
    f["credit_chg"] = d63(m["BAA10Y"])
    icsa4 = m["ICSA"].rolling(28, min_periods=20).mean()
    f["claims_vs_low"] = icsa4 / m["ICSA"].rolling(365, min_periods=200).min() - 1
    f["claims_yoy"] = icsa4 / icsa4.shift(252) - 1
    u3 = m["UNRATE"].rolling(90, min_periods=60).mean()
    f["sahm"] = u3 - u3.rolling(365, min_periods=200).min()
    f["cpi_yoy"] = m["CPIAUCSL"] / m["CPIAUCSL"].shift(365) - 1
    f["cpi_accel"] = (m["CPIAUCSL"] / m["CPIAUCSL"].shift(91)) ** 4 - 1 - f["cpi_yoy"]
    f["indpro_yoy"] = m["INDPRO"] / m["INDPRO"].shift(365) - 1
    f["permits_yoy"] = m["PERMIT"] / m["PERMIT"].shift(365) - 1
    f["nfci"] = m["NFCI"]
    f["nfci_chg"] = m["NFCI"] - m["NFCI"].shift(91)
    return f


def asset_features(und: pd.Series, spy: pd.Series, L: float, sign: int = 1) -> pd.DataFrame:
    p = und.ffill()
    lr = np.log(p).diff()
    f = pd.DataFrame(index=p.index)
    for n in (21, 63, 126, 252):
        f[f"mom{n}"] = sign * (np.log(p) - np.log(p.shift(n)))
    f["mom12_1"] = sign * (np.log(p.shift(21)) - np.log(p.shift(252)))
    f["dist200"] = sign * (p / p.rolling(200, min_periods=150).mean() - 1)
    f["dist50"] = sign * (p / p.rolling(50, min_periods=40).mean() - 1)
    ma50 = p.rolling(50, min_periods=40).mean()
    f["ma50_slope"] = sign * (ma50 / ma50.shift(21) - 1)
    f["vol20"] = lr.rolling(20, min_periods=15).std() * np.sqrt(252)
    f["vol63"] = lr.rolling(63, min_periods=40).std() * np.sqrt(252)
    f["vol_ratio"] = f["vol20"] / f["vol63"]
    f["dd252"] = p / p.rolling(252, min_periods=120).max() - 1
    f["rs_spy63"] = sign * (np.log(p / p.shift(63)) - np.log(spy / spy.shift(63)))
    f["decay"] = abs(L) * (abs(L) - 1) / 2 * f["vol20"] ** 2          # expected annual volatility drag
    f["lev"] = L
    return f


@dataclass
class Universe:
    names: list
    prod: pd.DataFrame          # product total-return index per asset name
    feats: dict                 # name -> feature frame
    sleeve: dict                # name -> sleeve name (for asset id)


def universe(d: dict, inverse: bool = False) -> Universe:
    spy = d["und"]["sp500"]
    names, prod, feats, sl = [], {}, {}, {}
    for s in SLEEVES:
        names.append(s.product)
        prod[s.product] = d["prod"][s.name]
        feats[s.product] = asset_features(d["und"][s.name], spy, s.leverage)
        sl[s.product] = s.name
    if inverse:
        for name, (t, L) in INVERSE.items():
            names.append(t)
            prod[t] = d["inv"][name]
            feats[t] = asset_features(d["und"][name], spy, L, sign=-1)
            sl[t] = name + "_inv"
    return Universe(names, pd.DataFrame(prod), feats, sl)


def panel(u: Universe, mf: pd.DataFrame | None, cash: pd.Series) -> pd.DataFrame:
    """Long frame (date, asset) with features and the forward excess-return label."""
    fwd_cash = cash.shift(-(H + 1)) / cash.shift(-1) - 1
    rows = []
    for i, a in enumerate(u.names):
        f = u.feats[a].copy()
        f["asset"] = i
        if mf is not None:
            f = f.join(mf)
        p = u.prod[a]
        f["y"] = (p.shift(-(H + 1)) / p.shift(-1) - 1) - fwd_cash
        f["avail"] = p.notna() & f["mom252"].notna()
        f["ticker"] = a
        rows.append(f)
    out = pd.concat(rows).reset_index().rename(columns={"index": "date", "Date": "date"})
    return out[out["avail"]].drop(columns="avail")


# ----------------------------------------------------------------------------- ML walk-forward
def walk_forward(df: pd.DataFrame, feats: list, first_test="2006-01-03", retrain=63, seed=7) -> pd.DataFrame:
    import lightgbm as lgb
    df = df.assign(date=pd.to_datetime(df["date"]))
    dates = pd.DatetimeIndex(sorted(df["date"].unique()))
    test_dates = dates[dates >= pd.Timestamp(first_test)]
    preds = []
    params = dict(objective="regression", learning_rate=0.03, num_leaves=15, min_data_in_leaf=200,
                  feature_fraction=0.7, bagging_fraction=0.7, bagging_freq=1, lambda_l2=10.0, verbose=-1,
                  seed=seed, num_threads=int(os.environ.get("QTS_THREADS", 4)), deterministic=True)
    for k in range(0, len(test_dates), retrain):
        block = test_dates[k:k + retrain]
        cut = block[0]
        pos = dates.searchsorted(cut)
        train_end = dates[max(0, pos - H - 2)]                       # purge: labels must end before `cut`
        tr = df[(df["date"] <= train_end) & df["y"].notna()]
        y = tr["y"].clip(-0.6, 0.6)
        m = lgb.train(params, lgb.Dataset(tr[feats], y, categorical_feature=["asset"]), num_boost_round=300)
        te = df[df["date"].isin(block)]
        preds.append(te[["date", "ticker", "y"]].assign(pred=m.predict(te[feats])))
    return pd.concat(preds)


# ----------------------------------------------------------------------------- portfolio backtest
def backtest(weights_fn, prod: pd.DataFrame, cash: pd.Series, dates, rebal=REBAL, fee=FEE, start=None):
    """weights_fn(date) -> {ticker: weight} (sum <= 1; rest in cash). Decide at close t, fill at close t+1."""
    rets = prod.pct_change().fillna(0.0)
    rc = cash.pct_change().fillna(0.0)
    idx = prod.index[(prod.index >= (start or dates[0]))]
    w = pd.Series(0.0, index=prod.columns)
    nav, out, fees, turn, wl, pending = 1.0, [], 0.0, 0.0, {}, None
    for i, d in enumerate(idx):
        r = float((w * rets.loc[d]).sum() + (1 - w.sum()) * rc.loc[d])
        nav *= 1 + r
        # drift
        if w.sum() > 0:
            g = w * (1 + rets.loc[d])
            w = g / (1 + r)
        if pending is not None:                               # execute yesterday's decision at today's close
            tgt = pd.Series(pending).reindex(prod.columns).fillna(0.0)
            tr = float((tgt - w).abs().sum())
            c = tr * fee
            nav *= 1 - c
            fees += c
            turn += tr
            w = tgt
            pending = None
        if i % rebal == 0:
            pending = weights_fn(d, w)
        out.append((d, nav, float(w.sum())))
        wl[d] = w.copy()
    s = pd.DataFrame(out, columns=["date", "nav", "exposure"]).set_index("date")
    yrs = len(s) / 252
    return dict(nav=s["nav"], exposure=s["exposure"], fees=fees / yrs, turnover=turn / yrs,
                weights=pd.DataFrame(wl).T)


def stats(nav: pd.Series, rf: pd.Series) -> dict:
    r = nav.pct_change().dropna()
    yrs = len(r) / 252
    ex = r - rf.reindex(r.index).fillna(0)
    dd = nav / nav.cummax() - 1
    cagr = nav.iloc[-1] ** (1 / yrs) - 1 if nav.iloc[0] == 1 else (nav.iloc[-1] / nav.iloc[0]) ** (1 / yrs) - 1
    return dict(cagr=cagr, vol=r.std() * np.sqrt(252), sharpe=ex.mean() / r.std() * np.sqrt(252) if r.std() else 0,
                mdd=dd.min(), calmar=cagr / -dd.min() if dd.min() < 0 else np.nan)


# ----------------------------------------------------------------------------- strategies
def ml_weights(pred: pd.DataFrame, prod: pd.DataFrame, k=2, hurdle=0.01, keep_rank=4, cap=0.6):
    P = pred.pivot(index="date", columns="ticker", values="pred")
    vol = np.log(prod).diff().rolling(20, min_periods=15).std() * np.sqrt(252)

    def fn(d, w_now):
        if d not in P.index:
            return w_now.to_dict()
        p = P.loc[d].dropna().sort_values(ascending=False)
        held = [t for t, x in w_now.items() if x > 1e-6]
        ranks = {t: i for i, t in enumerate(p.index)}
        keep = [t for t in held if t in ranks and ranks[t] < keep_rank and p[t] > 0]   # hysteresis: fewer trades
        pick = keep + [t for t in p.index if p[t] > hurdle and t not in keep][: max(0, k - len(keep))]
        pick = pick[:k]
        if not pick:
            return {}
        iv = {t: 1 / max(float(vol.at[d, t]) if np.isfinite(vol.at[d, t]) else 1.0, 0.1) for t in pick}
        tot = sum(iv.values())
        return {t: min(cap, v / tot) for t, v in iv.items()}
    return fn


def trend_ew(und: pd.DataFrame, prod_names: dict):
    ma = und.rolling(200, min_periods=150).mean()

    def fn(d, w_now):
        up = [s for s in und.columns if np.isfinite(ma.at[d, s]) and und.at[d, s] > ma.at[d, s]]
        n = len(prod_names)
        return {prod_names[s]: 1 / n for s in up}
    return fn


def dual_momentum(und: pd.DataFrame, prod_names: dict, k=2):
    ma = und.rolling(200, min_periods=150).mean()
    mom = sum(np.log(und / und.shift(n)) for n in (63, 126, 252)) / 3

    def fn(d, w_now):
        c = [(mom.at[d, s], s) for s in und.columns
             if np.isfinite(mom.at[d, s]) and np.isfinite(ma.at[d, s]) and und.at[d, s] > ma.at[d, s] and mom.at[d, s] > 0]
        top = [s for _, s in sorted(c, reverse=True)[:k]]
        return {prod_names[s]: 1 / k for s in top}
    return fn


def single_trend(und: pd.Series, prod_name: str):
    ma = und.rolling(200, min_periods=150).mean()
    return lambda d, w: ({prod_name: 1.0} if np.isfinite(ma.get(d, np.nan)) and und.get(d) > ma.get(d) else {})


QUADRANTS = {   # a-priori macro playbook (growth / inflation regimes)
    "goldilocks": {"TQQQ": 0.5, "SOXL": 0.25, "TNA": 0.25},          # growth up, inflation down
    "reflation": {"ERX": 0.35, "EDC": 0.3, "FAS": 0.35},              # growth up, inflation up
    "deflation": {"TMF": 0.6, "UGL": 0.2},                            # growth down, inflation down (+20% cash)
    "stagflation": {"UGL": 0.4, "NUGT": 0.2},                         # growth down, inflation up (+40% cash)
}


def macro_regime(mf: pd.DataFrame) -> pd.Series:
    growth = ((mf["claims_yoy"] < 0.05).astype(int) + (mf["credit_chg"] < 0).astype(int)
              + (mf["curve_3m_chg"] > 0).astype(int) + (mf["nfci_chg"] < 0).astype(int)) >= 2
    be = mf["breakeven_chg"].fillna(mf["oil_63"]) if "oil_63" in mf else mf["breakeven_chg"]
    infl = ((mf["cpi_accel"] > 0).astype(int) + (be > 0).astype(int)) >= 1
    reg = np.where(growth & ~infl, "goldilocks", np.where(growth & infl, "reflation",
                                                          np.where(~growth & ~infl, "deflation", "stagflation")))
    return pd.Series(reg, index=mf.index)


def macro_rule(reg: pd.Series, und_ma_ok=None):
    def fn(d, w_now):
        q = QUADRANTS[reg.get(d, "deflation")]
        if und_ma_ok is not None:
            q = {t: x for t, x in q.items() if und_ma_ok(d, t)}
        return dict(q)
    return fn


# ----------------------------------------------------------------------------- run
def run(out_dir="reports/macro_letf"):
    from pathlib import Path
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    d = build()
    px, rf, cash = d["px"], d["rf"], d["cash"]
    mf = macro_features(d["macro"], px)
    u = universe(d)
    ui = universe(d, inverse=True)
    prod_names = {s.name: s.product for s in SLEEVES}
    und = d["und"]
    dates = u.prod.index[u.prod.index >= "2006-01-03"]
    results, extra = {}, {}

    def bt(name, fn, prod=u.prod):
        r = backtest(fn, prod, cash, dates)
        results[name] = r
        print(f"{name:45s} CAGR {stats(r['nav'], rf)['cagr']:+.1%}  ({time.time() - t0:.0f}s)", flush=True)

    # --- benchmarks / baselines
    for t in ("TQQQ", "SOXL", "UPRO", "TMF"):
        bt(f"B&H {t} (rebuilt)", lambda dd, w, t=t: {t: 1.0})
    qqq = pd.DataFrame({"QQQ": und["nasdaq100"], "SPY": und["sp500"]})
    results["B&H QQQ (1x)"] = backtest(lambda dd, w: {"QQQ": 1.0}, qqq, cash, dates, fee=0.0)
    results["B&H SPY (1x)"] = backtest(lambda dd, w: {"SPY": 1.0}, qqq, cash, dates, fee=0.0)
    bt("Equal weight all 12 (weekly)", lambda dd, w: {t: 1 / len(u.names) for t in u.names
                                                       if np.isfinite(u.prod.at[dd, t])})
    bt("TQQQ + 200-day trend", single_trend(und["nasdaq100"], "TQQQ"))
    bt("Trend: all sleeves above 200-day, equal", trend_ew(und, prod_names))
    bt("Dual momentum top-2 (trend-confirmed, 'late')", dual_momentum(und, prod_names))
    reg = macro_regime(mf)
    extra["regime"] = reg
    bt("Macro quadrant rule (leading macro only, 'early')", macro_rule(reg))
    sl_of = {s.product: s.name for s in SLEEVES}
    ma200 = und.rolling(200, min_periods=150).mean()
    ok = lambda dd, t: und.at[dd, sl_of[t]] > ma200.at[dd, sl_of[t]]                # noqa: E731
    bt("Macro quadrant + 200-day trend confirm (combo)", macro_rule(reg, ok))

    # --- ML
    tech = [c for c in u.feats["TQQQ"].columns] + ["asset"]
    mac = list(mf.columns)
    P = panel(u, mf, cash)
    preds = {}
    for label, feats, frame in [("ML technical only", tech, P),
                                ("ML technical + macro", tech + mac, P)]:
        preds[label] = walk_forward(frame, feats)
        bt(label + " (top-2)", ml_weights(preds[label], u.prod))
    Pi = panel(ui, mf, cash)
    preds["ML technical + macro + inverse"] = walk_forward(Pi, tech + mac)
    bt("ML technical + macro + inverse (top-2)", ml_weights(preds["ML technical + macro + inverse"], ui.prod), ui.prod)
    preds["ML macro only"] = walk_forward(P, ["asset", "lev"] + mac)
    bt("ML macro only, no price trend (top-2)", ml_weights(preds["ML macro only"], u.prod))
    for k in (1, 3):
        bt(f"ML technical + macro (top-{k})", ml_weights(preds["ML technical + macro"], u.prod, k=k))
    # seeds: robustness of the main model
    for sd in (11, 23):
        pr = walk_forward(P, tech + mac, seed=sd)
        bt(f"ML technical + macro (top-2), seed {sd}", ml_weights(pr, u.prod))

    # --- tables
    rows = {}
    for name, r in results.items():
        nav = r["nav"]
        s = stats(nav, rf)
        s_dev = stats(nav.loc[:DEV_END] / nav.loc[:DEV_END].iloc[0], rf)
        hold = nav.loc[DEV_END:]
        s_ho = stats(hold / hold.iloc[0], rf)
        rows[name] = dict(cagr=s["cagr"], sharpe=s["sharpe"], mdd=s["mdd"], calmar=s["calmar"],
                          cagr_dev=s_dev["cagr"], sharpe_dev=s_dev["sharpe"], cagr_hold=s_ho["cagr"],
                          sharpe_hold=s_ho["sharpe"], mdd_hold=s_ho["mdd"], turnover=r["turnover"],
                          fees=r["fees"], exposure=r["exposure"].mean())
    table = pd.DataFrame(rows).T
    table.to_csv(out / "summary.csv")
    navs = pd.DataFrame({k: r["nav"] for k, r in results.items()})
    navs.to_csv(out / "navs.csv")
    yearly = navs.resample("YE").last().pct_change()
    yearly.iloc[0] = navs.resample("YE").last().iloc[0] / navs.iloc[0] - 1
    yearly.index = yearly.index.year
    yearly.T.to_csv(out / "yearly.csv")
    acc = {}
    for label, pr in preds.items():
        pr = pr.dropna(subset=["y"])
        from sklearn.metrics import roc_auc_score
        ic = pr.groupby("date").apply(lambda g: g["pred"].corr(g["y"], method="spearman")).mean()
        top = pr.loc[pr.groupby("date")["pred"].idxmax()]
        acc[label] = dict(auc=roc_auc_score(pr["y"] > 0, pr["pred"]), ic=ic,
                          sign_acc=((pr["pred"] > 0) == (pr["y"] > 0)).mean(),
                          top_pick_hit=(top["y"] > 0).mean(), base_rate=(pr["y"] > 0).mean(),
                          top_pick_avg=top["y"].mean(), all_avg=pr["y"].mean())
    pd.DataFrame(acc).T.to_csv(out / "accuracy.csv")
    pd.DataFrame(d["calib"]).T.to_csv(out / "calibration.csv")
    reg.to_csv(out / "macro_regime.csv")
    import pickle
    with open(out / "_raw.pkl", "wb") as f:
        pickle.dump(dict(results={k: {kk: vv for kk, vv in r.items() if kk != "weights"} for k, r in results.items()},
                         weights={k: r["weights"] for k, r in results.items()}, preds=preds), f)
    print(table[["cagr", "sharpe", "mdd", "cagr_dev", "cagr_hold", "sharpe_hold", "turnover"]].round(3).to_string())
    print(pd.DataFrame(acc).T.round(3).to_string())
    return table


if __name__ == "__main__":
    run()
