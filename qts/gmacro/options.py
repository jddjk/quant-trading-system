"""Option-pricing extension: Black-Scholes, volatility forecasts, variance risk premium, conditional put-writing.

    python -m qts.gmacro.options [--out DIR]     -> options.csv, putwrite_navs.csv, OPTIONS_RESULTS.md

* `bs_price`, `bs_greeks`, `implied_vol`: European options, continuous dividend yield, vectorised.
* `har_forecast`: HAR-RV (Corsi 2009) forecast of the next month's realised volatility, refit online.
* VRP = VIX - forecast realised vol: the premium option sellers collect; the macro question is *when* it pays.
* `putwrite`: cash-secured monthly S&P 500 put writing priced off VIX (no option quote history is free), with
  an implied-vol multiplier and a premium haircut for the bid-ask spread. Validated against the CBOE PutWrite
  index (^PUT), which writes 1-month ATM puts monthly.
* Conditional writing: write only when the forecast VRP is positive and/or the macro stack is not bearish on
  equities, else hold T-bills. Selection 2008-2016, report 2017-2026, as in the main experiment.
"""
from __future__ import annotations

import argparse
import math
import warnings
from statistics import NormalDist

import numpy as np
import pandas as pd

from ..config import REPORTS_DIR

_N = NormalDist()
_cdf = np.vectorize(_N.cdf)
_pdf = np.vectorize(_N.pdf)


def _d1d2(S, K, T, r, sigma, q=0.0):
    S, K, T, sigma = map(lambda x: np.asarray(x, float), (S, K, T, sigma))
    vt = sigma * np.sqrt(np.maximum(T, 1e-12))
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / vt
    return d1, d1 - vt


def bs_price(S, K, T, r, sigma, cp: str = "p", q: float = 0.0):
    """Black-Scholes price. cp 'c' or 'p'. At T <= 0 returns intrinsic value."""
    S, K, T = np.asarray(S, float), np.asarray(K, float), np.asarray(T, float)
    d1, d2 = _d1d2(S, K, T, r, sigma, q)
    df, dq = np.exp(-r * T), np.exp(-q * T)
    if cp == "c":
        px = S * dq * _cdf(d1) - K * df * _cdf(d2)
        intr = np.maximum(S - K, 0.0)
    else:
        px = K * df * _cdf(-d2) - S * dq * _cdf(-d1)
        intr = np.maximum(K - S, 0.0)
    return np.where(T > 0, px, intr)


def bs_greeks(S, K, T, r, sigma, cp: str = "p", q: float = 0.0) -> dict:
    d1, d2 = _d1d2(S, K, T, r, sigma, q)
    S, K, T, sigma = (np.asarray(x, float) for x in (S, K, T, sigma))
    dq, df = np.exp(-q * T), np.exp(-r * T)
    gamma = dq * _pdf(d1) / (S * sigma * np.sqrt(T))
    vega = S * dq * _pdf(d1) * np.sqrt(T) / 100            # per vol point
    if cp == "c":
        delta = dq * _cdf(d1)
        theta = (-S * dq * _pdf(d1) * sigma / (2 * np.sqrt(T)) - r * K * df * _cdf(d2) + q * S * dq * _cdf(d1)) / 365
    else:
        delta = -dq * _cdf(-d1)
        theta = (-S * dq * _pdf(d1) * sigma / (2 * np.sqrt(T)) + r * K * df * _cdf(-d2) - q * S * dq * _cdf(-d1)) / 365
    return dict(delta=delta, gamma=gamma, vega=vega, theta=theta)


def implied_vol(price, S, K, T, r, cp: str = "p", q: float = 0.0, lo=1e-4, hi=5.0, tol=1e-8) -> float:
    """Implied volatility by bisection (robust; prices outside no-arbitrage bounds return nan)."""
    f = lambda s: float(bs_price(S, K, T, r, s, cp, q)) - price
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        return float("nan")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if abs(fm) < tol:
            return mid
        if flo * fm < 0:
            hi = mid
        else:
            lo, flo = mid, fm
    return 0.5 * (lo + hi)


# --------------------------------------------------------------------------------------------- volatility
def har_forecast(close: pd.Series, horizon: int = 21, refit: int = 21, min_obs: int = 756) -> pd.DataFrame:
    """HAR-RV forecast of annualised realised vol over the next `horizon` days, fitted only on matured data.

    Returns DataFrame[rv_d, rv_w, rv_m, forecast, realised] (vol in %, annualised)."""
    r = np.log(close).diff()
    rv = r ** 2 * 252
    X = pd.DataFrame({"rv_d": rv, "rv_w": rv.rolling(5).mean(), "rv_m": rv.rolling(22).mean()})
    y = rv.rolling(horizon).mean().shift(-horizon)                    # next `horizon` days, realised
    fc = pd.Series(np.nan, index=close.index)
    beta = None
    idx = close.index
    for i in range(len(idx)):
        if i % refit == 0 and i - horizon >= min_obs:
            sl = slice(0, i - horizon)                                # labels fully realised by day i
            d = pd.concat([X.iloc[sl], y.iloc[sl]], axis=1).dropna()
            A = np.column_stack([np.ones(len(d)), np.log(d[["rv_d", "rv_w", "rv_m"]].clip(lower=1e-6))])
            beta = np.linalg.lstsq(A, np.log(d.iloc[:, -1].clip(lower=1e-6)), rcond=None)[0]
            resid_var = np.var(np.log(d.iloc[:, -1].clip(lower=1e-6)) - A @ beta)
        if beta is not None and X.iloc[i].notna().all():
            a = np.r_[1.0, np.log(X.iloc[i].clip(lower=1e-6).to_numpy())]
            fc.iloc[i] = math.exp(a @ beta + resid_var / 2)
    out = X.apply(np.sqrt) * 100
    out["forecast"] = np.sqrt(fc) * 100
    out["realised"] = np.sqrt(y) * 100
    return out


# --------------------------------------------------------------------------------------------- put-writing
def putwrite(spx: pd.Series, vix: pd.Series, rf_annual: pd.Series, moneyness: float = 1.0, iv_mult: float = 1.0,
             skew_slope: float = 0.0, spread: float = 0.03, roll_days: int = 21, tenor_days: int = 30,
             exposure: pd.Series | None = None, start: str = "2008-01-01") -> pd.DataFrame:
    """Cash-secured put writing, rolled every `roll_days` trading days.

    IV(K) = VIX/100 * iv_mult + skew_slope * (1 - K/S) (puts below spot are dearer). Premium received is cut by
    `spread` (fraction of premium) for the bid-ask. `exposure` (0..1) scales the number of puts written at a
    roll; the rest of the collateral earns T-bills. The caller must lag `exposure` so the value at a roll date
    was known before that close (main() uses the previous day's signal). Daily mark-to-market at close."""
    df = pd.concat([spx, vix, rf_annual], axis=1, keys=["S", "vix", "r"]).dropna().loc[start:]
    S, V, R = df.S.to_numpy(), df.vix.to_numpy() / 100, df.r.to_numpy()
    n = len(df)
    nav = np.empty(n)
    nav_v, cash, puts, K, T0, k_i, e = 1.0, 1.0, 0.0, np.nan, 0, 0, 0.0
    expo = exposure.reindex(df.index).ffill().fillna(1.0).to_numpy() if exposure is not None else np.ones(n)
    written = np.full(n, np.nan)                                     # exposure chosen at each roll
    for i in range(n):
        if i > 0:
            cash *= 1 + R[i - 1] / 252
        days_left = tenor_days - (i - T0) * 365 / 252 if puts else 0
        if puts and (i - T0) >= roll_days:                            # expiry: cash settle at intrinsic
            cash -= puts * max(K - S[i], 0.0)
            puts = 0.0
        if puts == 0.0:                                               # roll: write new puts on this close
            nav_now = cash
            e = float(np.clip(expo[i], 0.0, 1.0))
            K = moneyness * S[i]
            iv = V[i] * iv_mult + skew_slope * (1 - moneyness)
            prem = float(bs_price(S[i], K, tenor_days / 365, R[i], iv, "p"))
            puts = e * nav_now / K                                    # fully cash-secured
            cash += puts * prem * (1 - spread)
            T0, k_i = i, k_i + 1
            written[i] = e
            days_left = tenor_days
        iv_now = V[i] * iv_mult + skew_slope * (1 - K / S[i])
        mtm = float(bs_price(S[i], K, max(days_left, 0) / 365, R[i], iv_now, "p")) if puts else 0.0
        nav_v = cash - puts * mtm
        nav[i] = nav_v
    return pd.DataFrame({"nav": nav, "written": written}, index=df.index)



def _stats(nav: pd.Series, rf_daily: pd.Series, a, b) -> dict:
    x = nav.loc[a:b].pct_change().dropna()
    if len(x) < 60:
        return {}
    ex = x - rf_daily.reindex(x.index).fillna(0)
    v = nav.loc[a:b]
    yrs = len(x) / 252
    return dict(sharpe=ex.mean() / ex.std() * np.sqrt(252), cagr=(v.iloc[-1] / v.iloc[0]) ** (1 / yrs) - 1,
                vol=x.std() * np.sqrt(252), mdd=(v / v.cummax() - 1).min(),
                skew=float(x.skew()), worst_day=float(x.min()))


def main(argv=None):
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPORTS_DIR / "gmacro"))
    a = ap.parse_args(argv)
    from pathlib import Path

    from . import learners as L
    from .data import build
    from .signals import asset_signals, macro_signals
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    md = build()
    c = md.close
    spx, vix, put_idx = c["^SPX"].dropna(), c["^VIX"].dropna(), c["^PUT"].dropna()
    rf_ann = (c["^IRX"].ffill() / 100)
    rf_d = md.rf
    periods = {"sel": ("2008-01-01", "2016-12-31"), "hold": ("2017-01-01", None), "full": ("2008-01-01", None)}

    # 1) volatility forecast and VRP
    har = har_forecast(spx)
    vrp = pd.DataFrame({"vix": vix, "har_forecast": har.forecast, "realised_next21": har.realised}).dropna(subset=["vix"])
    vrp["vrp_forecast"] = vrp.vix - vrp.har_forecast
    vrp["vrp_realised"] = vrp.vix - vrp.realised_next21
    ev = vrp.loc["2008":].dropna()
    vol_eval = dict(
        mae_har=float((ev.har_forecast - ev.realised_next21).abs().mean()),
        mae_vix=float((ev.vix - ev.realised_next21).abs().mean()),
        mae_rw=float((har.rv_m.reindex(ev.index) - ev.realised_next21).abs().mean()),
        vrp_mean=float(ev.vrp_realised.mean()), vrp_pos_share=float((ev.vrp_realised > 0).mean()),
        corr_vrpfc_vrprealised=float(ev.vrp_forecast.corr(ev.vrp_realised)))

    # 2) calibrate the synthetic writer on the overlap with the CBOE PutWrite index (descriptive)
    pi = put_idx.loc["2008":]
    cal = []
    for m in (0.85, 0.9, 0.95, 1.0):
        for sp in (0.0, 0.03, 0.06):
            pw = putwrite(spx, vix, rf_ann, iv_mult=m, spread=sp)["nav"]
            j = pd.concat([pw, pi], axis=1, keys=["syn", "put"]).dropna()
            mr = j.resample("ME").last().pct_change().dropna()
            cal.append(dict(iv_mult=m, spread=sp, corr_monthly=mr.syn.corr(mr.put),
                            cagr_syn=_stats(j.syn, rf_d, None, None)["cagr"], cagr_put=_stats(j.put, rf_d, None, None)["cagr"],
                            te=float((mr.syn - mr.put).std() * np.sqrt(12))))
    cal = pd.DataFrame(cal)
    cal["cagr_gap"] = (cal.cagr_syn - cal.cagr_put).abs()
    best = cal.sort_values(["cagr_gap", "te"]).iloc[0]
    m_star, sp_star = float(best.iv_mult), float(best.spread)

    # 3) conditional writing: VRP gate and macro gate (both causal)
    Z = macro_signals(md)[1]
    g = L.make_grid(md, Z, asset_signals(md), 20)
    spy = g.assets.index("SPY")
    pri = pd.Series(L.prior(g)[:, spy] / g.volH[:, spy], index=g.dates)
    clu = pd.Series(L.cluster(g)[:, spy] / g.volH[:, spy], index=g.dates)
    gates = {
        "always": None,
        "VRP>0": (vrp.vrp_forecast > 0).astype(float),
        "VRP>2": (vrp.vrp_forecast > 2).astype(float),
        "macro prior not bearish": (pri >= 0).astype(float),
        "macro regime not bearish": (clu.fillna(0) >= 0).astype(float),
        "VRP>0 and macro prior": ((vrp.vrp_forecast > 0).astype(float) * (pri.reindex(vrp.index, method="ffill") >= 0)),
        "half when VRP<=0": (0.5 + 0.5 * (vrp.vrp_forecast > 0)).astype(float),
    }
    rows, navs = [], {}
    for mon in (1.0, 0.95):
        for gname, gate in gates.items():
            pw = putwrite(spx, vix, rf_ann, moneyness=mon, iv_mult=m_star, spread=sp_star,
                          exposure=None if gate is None else gate.reindex(spx.index).ffill().shift(1))
            key = f"putwrite {int(mon * 100)}% / {gname}"
            navs[key] = pw.nav
            r = dict(strategy=key, written_share=float(pw.written.dropna().mean()))
            for p, (s0, s1) in periods.items():
                r.update({f"{k}_{p}": v for k, v in _stats(pw.nav, rf_d, s0, s1).items()})
            rows.append(r)
    for name, s in {"CBOE PutWrite index": put_idx, "S&P 500 (price)": spx}.items():
        navs[name] = s.loc["2008":] / s.loc["2008":].iloc[0]
        r = dict(strategy=name)
        for p, (s0, s1) in periods.items():
            r.update({f"{k}_{p}": v for k, v in _stats(navs[name], rf_d, s0, s1).items()})
        rows.append(r)
    res = pd.DataFrame(rows)
    res.to_csv(out / "options.csv", index=False)
    cal.to_csv(out / "putwrite_calibration.csv", index=False)
    pd.DataFrame(navs).to_csv(out / "putwrite_navs.csv")
    vrp.to_csv(out / "vrp.csv")

    from .experiment import _md
    gk = bs_greeks(100, 100, 30 / 365, 0.04, 0.2, "p")
    lines = [
        f"# Options extension: results ({pd.Timestamp.today().date()})\n",
        "Generated by `python -m qts.gmacro.options`. S&P 500 puts priced with Black-Scholes off VIX (no free option "
        "quote history); validated against the CBOE PutWrite index.\n",
        "## Volatility forecast (2008-2026, next 21 trading days, annualised vol points)\n",
        _md(pd.DataFrame([vol_eval])), "\n",
        "MAE: mean absolute error of the forecast against realised vol. VRP = VIX - realised vol.\n",
        "## Synthetic writer vs CBOE PutWrite index (calibration grid)\n",
        _md(cal.sort_values(["cagr_gap", "te"]).head(6), "{:.3f}"), "\n",
        f"Chosen: IV = VIX x {m_star:.2f}, premium haircut {sp_star:.0%}.\n",
        "## Conditional put writing (monthly, cash-secured; selection 2008-16, report 2017-26)\n",
        _md(res[["strategy", "written_share", "sharpe_sel", "sharpe_hold", "cagr_hold", "vol_hold", "mdd_hold",
                 "skew_hold", "sharpe_full", "mdd_full"]]), "\n",
        "## Sanity check: 30-day ATM put, S=K=100, r=4%, vol 20%\n",
        f"price {float(bs_price(100, 100, 30 / 365, 0.04, 0.2, 'p')):.3f}, delta {float(gk['delta']):.3f}, "
        f"gamma {float(gk['gamma']):.4f}, vega {float(gk['vega']):.3f}/pt, theta {float(gk['theta']):.4f}/day\n",
    ]
    (out / "OPTIONS_RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
    print(res[["strategy", "sharpe_sel", "sharpe_hold", "cagr_full", "mdd_full"]].round(2).to_string())
    print(cal.sort_values(["cagr_gap", "te"]).head(4).round(3).to_string())
    print(vol_eval)


if __name__ == "__main__":
    main()
