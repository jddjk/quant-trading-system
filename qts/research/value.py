"""Value ("undervalued stocks") strategies on survivorship-free data, then checked on tradable ETFs.

    python -m qts.research.value [--out DIR]       -> value_strategies.csv, value_navs.csv, VALUE_RESULTS.md

Why not the repository's own stock list: it is 100 names chosen in 2026, mostly winners, so "cheap stocks
among them" inherits hindsight (reports/stacking: the edge mostly disappears on names listed before 2015).
Value is the factor that suffers most from that, because the cheap stocks that went bankrupt are missing.

Data: Kenneth French's data library. Monthly returns of portfolios of all NYSE/AMEX/NASDAQ stocks (CRSP,
delisting returns included) sorted on book-to-market (B/M), earnings yield (E/P), cash-flow yield (CF/P),
size, operating profitability and past return. Accounting data are lagged at least six months (portfolios
formed each June from the prior fiscal year), so the sorts are point in time.

Protocol: every rule is fixed in advance. Choices that need data (which strategy "maximises return") are made
on 1963-07..1999-12 and judged on 2000-01..latest. Costs: an annual drag for each portfolio's turnover at
0.28% per unit traded (Toss 0.25% commission + spread), plus 0.28% x 2 per switch for timing rules. Leverage
pays T-bill + 1%.
Tradable check: the same ideas with US value ETFs (2004+) from Yahoo, at real prices.
"""
from __future__ import annotations

import argparse
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import CACHE_DIR, REPORTS_DIR

FF_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{}_CSV.zip"
CACHE = CACHE_DIR / "ff"
SELECT = ("1963-07", "1999-12")
HOLD = ("2000-01", None)
PERIODS = {"select 1963-99": SELECT, "holdout 2000-": HOLD, "value winter 2007-20": ("2007-01", "2020-12"),
           "2021-": ("2021-01", None), "ETF era 2004-": ("2004-02", None), "full 1963-": ("1963-07", None)}
COST = 0.0028                                   # per unit of weight traded
# one-way annual turnover of each building block (approximate, from the literature on these sorts)
TURNOVER = {"vw_value": 0.45, "ew_value": 0.65, "small_value": 0.6, "momentum": 3.0, "market": 0.05}
BORROW_SPREAD = 0.01


# --------------------------------------------------------------------------------------------- data
def _zip_text(name: str, max_age_days: float = 30) -> str:
    import time

    import requests
    p = CACHE / f"{name}.zip"
    if not p.exists() or time.time() - p.stat().st_mtime > max_age_days * 86400:
        r = requests.get(FF_URL.format(name), timeout=60)
        r.raise_for_status()
        CACHE.mkdir(parents=True, exist_ok=True)
        p.write_bytes(r.content)
    z = zipfile.ZipFile(p)
    return z.read(z.namelist()[0]).decode("latin1")


def parse_section(text: str, title: str, annual: bool = False) -> pd.DataFrame:
    """The table after the line containing `title` (monthly YYYYMM or annual YYYY index), in the file's units."""
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if title in l)
    hdr = next(i for i in range(start, start + 8) if lines[i].startswith(","))
    cols = [c.strip() for c in lines[hdr].split(",")[1:]]
    rows = []
    for l in lines[hdr + 1:]:
        parts = [x.strip() for x in l.split(",")]
        if not parts[0].isdigit():
            break
        rows.append([parts[0]] + [float(x) if x else np.nan for x in parts[1:len(cols) + 1]])
    df = pd.DataFrame(rows, columns=["k"] + cols).set_index("k")
    df = df.mask(df <= -99.99)
    if annual:
        df.index = df.index.astype(int)
    else:
        df.index = pd.PeriodIndex([f"{k[:4]}-{k[4:]}" for k in df.index], freq="M")
    return df


def load() -> dict:
    """Monthly returns (decimal) of the building blocks, plus the annual B/M spread between value and growth."""
    f3 = parse_section(_zip_text("F-F_Research_Data_Factors"), "Mkt-RF") / 100
    bm = _zip_text("Portfolios_Formed_on_BE-ME")
    ep = _zip_text("Portfolios_Formed_on_E-P")
    cf = _zip_text("Portfolios_Formed_on_CF-P")
    s25 = _zip_text("25_Portfolios_5x5")
    bo = _zip_text("25_Portfolios_BEME_OP_5x5")
    mom = _zip_text("10_Portfolios_Prior_12_2")
    vw = lambda t: parse_section(t, "Value Weight Returns -- Monthly") / 100
    ew = lambda t: parse_section(t, "Equal Weight Returns -- Monthly") / 100
    bm_vw, bm_ew = vw(bm), ew(bm)
    r = pd.DataFrame({
        "rf": f3["RF"], "market": f3["Mkt-RF"] + f3["RF"],
        "BM top 10% (VW)": bm_vw["Hi 10"], "BM top 30% (VW)": bm_vw["Hi 30"], "BM top 10% (EW)": bm_ew["Hi 10"],
        "BM bottom 10% (VW)": bm_vw["Lo 10"],
        "EP top 10% (VW)": vw(ep)["Hi 10"], "CFP top 10% (VW)": vw(cf)["Hi 10"],
        "small value (VW)": parse_section(s25, "Average Value Weighted Returns -- Monthly")["SMALL HiBM"] / 100,
        "mid value (VW)": parse_section(s25, "Average Value Weighted Returns -- Monthly")["ME3 BM5"] / 100,
        "big value (VW)": parse_section(s25, "Average Value Weighted Returns -- Monthly")["BIG HiBM"] / 100,
        "value+profitable (VW)": parse_section(bo, "Average Value Weighted Returns -- Monthly")["HiBM HiOP"] / 100,
        "value+profitable 2x2 (VW)": parse_section(bo, "Average Value Weighted Returns -- Monthly")[
            ["BM4 OP4", "BM4 OP5", "BM5 OP4", "HiBM HiOP"]].mean(axis=1) / 100,
        "momentum top 10% (VW)": vw(mom)["Hi PRIOR"],
    })
    bmv = parse_section(bm, "Value Weight Average of BE / ME", annual=True)
    spread = np.log(bmv["Hi 10"] / bmv["Lo 10"])          # value spread at each June formation
    return dict(r=r, spread=spread)


# --------------------------------------------------------------------------------------------- strategies
def _drag(kind: str) -> float:
    return TURNOVER[kind] * COST / 12


def net(x: pd.Series, kind: str) -> pd.Series:
    return x - _drag(kind)


def trend_gate(x: pd.Series, rf: pd.Series, months: int = 10) -> pd.Series:
    """1 when the asset's trailing `months` total return beat T-bills (known at the end of the prior month)."""
    cum = (1 + x).rolling(months).apply(np.prod, raw=True) - (1 + rf).rolling(months).apply(np.prod, raw=True)
    return (cum > 0).astype(float).where(cum.notna()).shift(1)


def timed(x: pd.Series, rf: pd.Series, gate: pd.Series, alt: pd.Series | None = None) -> pd.Series:
    """Hold x when gate (0..1) says so, else `alt` (T-bills by default); 0.28% x 2 per full switch."""
    alt = rf if alt is None else alt
    g = gate.reindex(x.index).fillna(1.0)
    switch = g.diff().abs().fillna(0.0)
    return g * x + (1 - g) * alt - switch * 2 * COST


def spread_gate(spread: pd.Series, index: pd.PeriodIndex, min_years: int = 15) -> pd.Series:
    """1 if the value spread formed in June of year t is above its expanding median (years <= t),
    applied July t .. June t+1; else 0. Needs `min_years` of history (1 before that)."""
    s = spread.sort_index()
    med = s.expanding(min_years).median()
    wide = (s >= med).astype(float).where(med.notna(), 1.0)
    out = pd.Series(np.nan, index=index)
    for y, v in wide.items():
        out[(index >= pd.Period(f"{y}-07", "M")) & (index <= pd.Period(f"{y + 1}-06", "M"))] = v
    return out


def vol_target(x: pd.Series, rf: pd.Series, target: float = 0.15, lookback: int = 36, cap: float = 2.0) -> pd.Series:
    """Leverage to hit `target` annual vol from trailing vol (known before the month), borrowing at T-bill + 1%."""
    vol = x.rolling(lookback).std().shift(1) * np.sqrt(12)
    lev = (target / vol).clip(upper=cap).fillna(1.0)
    borrow = (lev - 1).clip(lower=0) * (rf + BORROW_SPREAD / 12)
    cash = (1 - lev).clip(lower=0) * rf
    chg = lev.diff().abs().fillna(0.0)
    return lev * x - borrow + cash - chg * COST


def levered(x: pd.Series, rf: pd.Series, lev: float) -> pd.Series:
    return lev * x - (lev - 1) * (rf + BORROW_SPREAD / 12)


def strategies(d: dict) -> pd.DataFrame:
    r = d["r"].loc["1963-07":]
    rf = r["rf"]
    S = {"market": net(r["market"], "market")}
    vw = ["BM top 10% (VW)", "BM top 30% (VW)", "EP top 10% (VW)", "CFP top 10% (VW)", "big value (VW)",
          "mid value (VW)", "value+profitable (VW)", "value+profitable 2x2 (VW)"]
    for c in vw:
        S[c] = net(r[c], "vw_value")
    S["BM top 10% (EW)"] = net(r["BM top 10% (EW)"], "ew_value")
    S["small value (VW)"] = net(r["small value (VW)"], "small_value")
    S["growth: BM bottom 10% (VW)"] = net(r["BM bottom 10% (VW)"], "vw_value")
    S["value composite (BM+EP+CFP)"] = net(r[["BM top 10% (VW)", "EP top 10% (VW)", "CFP top 10% (VW)"]]
                                           .mean(axis=1), "vw_value")
    mom = net(r["momentum top 10% (VW)"], "momentum")
    S["momentum top 10% (VW)"] = mom
    S["value 50 + momentum 50"] = 0.5 * S["value composite (BM+EP+CFP)"] + 0.5 * mom
    S["small value 50 + momentum 50"] = 0.5 * S["small value (VW)"] + 0.5 * mom
    S["value+profitable 50 + momentum 50"] = 0.5 * S["value+profitable 2x2 (VW)"] + 0.5 * mom
    base = list(S)
    for c in ["value composite (BM+EP+CFP)", "small value (VW)", "value+profitable 2x2 (VW)",
              "value 50 + momentum 50", "small value 50 + momentum 50", "market"]:
        S[f"{c} | trend 10m"] = timed(S[c], rf, trend_gate(S[c], rf))
    sg = spread_gate(d["spread"], r.index)
    S["value composite | spread timing (else market)"] = timed(S["value composite (BM+EP+CFP)"], rf, sg,
                                                               alt=S["market"])
    S["small value | spread timing (else market)"] = timed(S["small value (VW)"], rf, sg, alt=S["market"])
    for c in ["value composite (BM+EP+CFP)", "small value (VW)", "value 50 + momentum 50",
              "value+profitable 50 + momentum 50", "market"]:
        S[f"{c} | vol target 15%"] = vol_target(S[c], rf)
        S[f"{c} | 1.5x"] = levered(S[c], rf, 1.5)
    out = pd.DataFrame(S)
    out["rf"] = rf
    return out, base


# --------------------------------------------------------------------------------------------- evaluation
def stats(x: pd.Series, rf: pd.Series, mkt: pd.Series | None = None) -> dict:
    x = x.dropna()
    if len(x) < 24:
        return {}
    ex = x - rf.reindex(x.index)
    w = (1 + x).cumprod()
    yrs = len(x) / 12
    out = dict(cagr=w.iloc[-1] ** (1 / yrs) - 1, vol=x.std() * np.sqrt(12),
               sharpe=ex.mean() / ex.std() * np.sqrt(12), mdd=(w / w.cummax() - 1).min(),
               worst_12m=((1 + x).rolling(12).apply(np.prod, raw=True) - 1).min(), growth_of_1=w.iloc[-1])
    if mkt is not None:
        m = mkt.reindex(x.index)
        d = x - m
        out["vs_market_pa"] = out["cagr"] - ((1 + m).prod() ** (1 / yrs) - 1)
        roll = ((1 + x).rolling(120).apply(np.prod, raw=True) > (1 + m).rolling(120).apply(np.prod, raw=True))
        out["beats_market_10y"] = float(roll[roll.index[119:]].mean()) if len(x) >= 120 else np.nan
        out["ir"] = d.mean() / d.std() * np.sqrt(12) if d.std() > 0 else np.nan
        out["t_vs_market"] = d.mean() / d.std() * np.sqrt(len(d)) if d.std() > 0 else np.nan
    return out


def evaluate(S: pd.DataFrame) -> pd.DataFrame:
    rf, mkt = S["rf"], S["market"]
    rows = []
    for c in S.columns.drop("rf"):
        r = dict(strategy=c)
        for p, (a, b) in PERIODS.items():
            r.update({f"{k} | {p}": v for k, v in stats(S[c].loc[a:b], rf, mkt).items()})
        rows.append(r)
    return pd.DataFrame(rows)


def etf_check(start: str = "2004-01-01") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Real ETF prices: S&P 500 vs value / small-value / pure-value ETFs, with and without the trend rule."""
    import yfinance as yf
    tick = {"SPY": "S&P 500 (SPY)", "IVE": "S&P 500 value (IVE)", "VTV": "large value (VTV)",
            "RPV": "S&P 500 pure value (RPV)", "VBR": "small value (VBR)", "IWN": "Russell 2000 value (IWN)",
            "AVUV": "small value, profitable (AVUV)", "MTUM": "momentum (MTUM)", "BIL": "T-bills (BIL)"}
    px = yf.download(list(tick), start=start, auto_adjust=True, progress=False)["Close"]
    px.index = pd.to_datetime(px.index).tz_localize(None)
    m = px.resample("ME").last().pct_change().iloc[1:]
    m.index = m.index.to_period("M")
    rf = m["BIL"].fillna(0.0)
    R = {}
    for t, name in tick.items():
        if t == "BIL":
            continue
        x = m[t].dropna()
        R[name] = x - 0.0028 * 0.05 / 12 if t == "SPY" else x
        if t in ("SPY", "VBR", "RPV", "IWN"):
            R[f"{name} | trend 10m"] = timed(x, rf, trend_gate(x, rf))
    both = pd.concat([m["VBR"], m["MTUM"]], axis=1).dropna()
    R["small value 50 + momentum 50 (VBR+MTUM)"] = both.mean(axis=1) - 0.5 * 0.0028 / 12
    E = pd.DataFrame(R)
    rows = []
    for c in E:
        x = E[c].dropna()
        r = dict(strategy=c, since=str(x.index[0]))
        r.update(stats(x, rf, E["S&P 500 (SPY)"]))
        same = E["S&P 500 (SPY)"].reindex(x.index)
        r["spy_cagr_same_period"] = (1 + same).prod() ** (12 / len(same)) - 1
        rows.append(r)
    return pd.DataFrame(rows), E


# --------------------------------------------------------------------------------------------- report
def _md(df: pd.DataFrame, pct: list, num: list) -> str:
    h = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    for _, r in df.iterrows():
        cells = []
        for c in df.columns:
            v = r[c]
            if isinstance(v, (float, np.floating)) and not np.isfinite(v):
                cells.append("")
            elif c in pct:
                cells.append(f"{v:+.1%}" if "vs" in c else f"{v:.1%}")
            elif c in num:
                cells.append(f"{v:.2f}")
            else:
                cells.append(str(v).replace("|", "\\|"))
        h += "| " + " | ".join(cells) + " |\n"
    return h


def report(ev: pd.DataFrame, base: list, etf: pd.DataFrame, out: Path, last: str) -> str:
    sel, hold = "select 1963-99", "holdout 2000-"
    ev = ev.copy()
    ev["rank_select"] = ev[f"cagr | {sel}"].rank(ascending=False)
    ev["rank_hold"] = ev[f"cagr | {hold}"].rank(ascending=False)
    rho = ev[["rank_select", "rank_hold"]].corr(method="spearman").iloc[0, 1]
    cols = {"strategy": "strategy", f"cagr | {sel}": "CAGR 63-99", f"cagr | {hold}": "CAGR 00-26",
            f"vs_market_pa | {hold}": "vs market 00-26", f"sharpe | {hold}": "Sharpe 00-26",
            f"mdd | {hold}": "MDD 00-26", f"worst_12m | {hold}": "worst 12m 00-26",
            f"cagr | value winter 2007-20": "CAGR 07-20", f"cagr | 2021-": "CAGR 21-26",
            f"beats_market_10y | full 1963-": "beats mkt in 10y windows"}
    cols[f"t_vs_market | {hold}"] = "t vs mkt 00-26"
    T = ev.sort_values(f"cagr | {sel}", ascending=False)[list(cols)].rename(columns=cols)
    pct = ["CAGR 63-99", "CAGR 00-26", "vs market 00-26", "MDD 00-26", "worst 12m 00-26", "CAGR 07-20",
           "CAGR 21-26", "beats mkt in 10y windows"]
    top = T.head(5)
    best = T.iloc[0]
    ecols = {"strategy": "ETF strategy", "since": "since", "cagr": "CAGR", "spy_cagr_same_period": "SPY same period",
             "sharpe": "Sharpe", "mdd": "MDD", "worst_12m": "worst 12m"}
    E = etf[list(ecols)].rename(columns=ecols)
    lines = [
        f"# Value strategies: results (data to {last})\n",
        "Generated by `python -m qts.research.value`. Monthly returns after estimated costs; ranks chosen on "
        "1963-99 only.\n",
        "## All strategies, sorted by 1963-99 CAGR (the in-sample choice)\n",
        _md(T, pct, ["Sharpe 00-26", "t vs mkt 00-26"]),
        f"\nRank correlation of CAGR, 1963-99 vs 2000-26: **{rho:.2f}**. In-sample winner: **{best.strategy}** "
        f"({best['CAGR 63-99']:.1%} -> {best['CAGR 00-26']:.1%}, market "
        f"{ev.set_index('strategy').at['market', f'cagr | {hold}']:.1%}).\n",
        "## Tradable check: US ETFs at real prices (monthly, from Yahoo)\n",
        _md(E, ["CAGR", "SPY same period", "MDD", "worst 12m"], ["Sharpe"]),
        "\n## The academic portfolios over the ETF era (2004-02 on)\n",
        _md(ev[["strategy", "cagr | ETF era 2004-", "vs_market_pa | ETF era 2004-", "sharpe | ETF era 2004-",
                "mdd | ETF era 2004-", "t_vs_market | ETF era 2004-"]]
            .sort_values("cagr | ETF era 2004-", ascending=False).head(15)
            .rename(columns=lambda c: c.replace(" | ETF era 2004-", "")),
            ["cagr", "vs_market_pa", "mdd"], ["sharpe", "t_vs_market"]),
    ]
    text = "\n".join(lines)
    (out / "VALUE_RESULTS.md").write_text(text, encoding="utf-8")
    return text


def main(argv=None):
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPORTS_DIR / "value"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d = load()
    S, base = strategies(d)
    ev = evaluate(S)
    ev.to_csv(out / "value_strategies.csv", index=False, float_format="%.5f")
    (1 + S.drop(columns="rf")).cumprod().to_csv(out / "value_navs.csv", float_format="%.5f")
    etf, E = etf_check()
    etf.to_csv(out / "value_etfs.csv", index=False, float_format="%.5f")
    txt = report(ev, base, etf, out, str(S.index[-1]))
    print(txt)


if __name__ == "__main__":
    main()
