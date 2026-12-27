"""How much of the macro-trend backtests comes from hindsight in the NFCI?   python -m qts.macro_letf.nfci_check

The Chicago Fed re-estimates the whole history of the NFCI every week, so today's file is not what was known at the
time. The strategies use only the sign of its 13-week change, one of four growth votes in `research.macro_regime`.
This reruns `macro_trend_tqqq` / `_aggr` with that vote (a) delayed, (b) taken from older published files
(reports/macro_letf/nfci_vintages.csv, FRED files kept by the Internet Archive), (c) replaced, (d) removed, and with
the macro overlays off. Output: reports/macro_letf/nfci_check.csv. `engine_navs()` does the same in the main engine.
"""
from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from . import data as D
from .research import backtest, fred_features, macro_regime, stats

VINTAGES = "reports/macro_letf/nfci_vintages.csv"
LAG = D.MACRO["NFCI"]
ASSETS = ["TQQQ", "TMF", "UGL"]


def vintages() -> pd.DataFrame:
    """date x file date; each column is the full history as published on that day."""
    v = pd.read_csv(VINTAGES, index_col=0, parse_dates=True)
    v.columns = pd.to_datetime(v.columns)
    return v


def _change(s: pd.Series, days: pd.DatetimeIndex, lag: int = LAG) -> pd.Series:
    """13-week change on calendar days, known `lag` days after the week it describes."""
    s = s.dropna()
    c = s - s.shift(13)
    c.index = c.index + pd.Timedelta(days=lag)
    return c.reindex(c.index.union(days)).ffill().reindex(days)


def older_files(now: pd.Series, days: pd.DatetimeIndex) -> pd.Series:
    """For each day the change in the first file published after it: hindsight limited to the gap between files
    (the first file, February 2017, covers everything before it; after the last one today's file is used)."""
    v, out = vintages(), _change(now, days)
    for c in sorted(v.columns, reverse=True):
        x = _change(v[c], days)
        m = days <= v[c].dropna().index[-1] + pd.Timedelta(days=LAG)
        out[m] = x[m]
    return out


def regimes(m: pd.DataFrame, index: pd.DatetimeIndex, vix: pd.Series) -> dict:
    """Quadrant per trading day for each treatment of the NFCI vote, computed as the live strategy does."""
    f = fred_features(m)
    days = f.index
    raw = m["NFCI"].dropna()                                       # weekly steps, already shifted by LAG
    now = raw[raw.index.dayofweek == 2]                            # Friday + 5 days = Wednesday
    now.index = now.index - pd.Timedelta(days=LAG)
    v = vix.dropna().reindex(vix.dropna().index.union(days)).ffill().reindex(days)

    def reg(chg=None, need=None):
        g = f.copy()
        if chg is not None:
            g["nfci_chg"] = chg
        if need is not None:                                       # no NFCI: a constant vote, so 2 of 3 or 1 of 3
            g["nfci_chg"] = {2: 1.0, 1: -1.0}[need]
        g = g.reindex(index, method="ffill")
        return macro_regime(g).where(g["cpi_accel"].notna(), "unknown")

    out = {"as published (today's file)": reg()}
    for w in (1, 2, 4, 8):
        out[f"NFCI {w} week{'s' * (w > 1)} later"] = reg(_change(now, days, LAG + 7 * w))
    out["NFCI from older files"] = reg(older_files(now, days))
    out["VIX 13-week change instead"] = reg(v - v.shift(91))
    out["no NFCI, 2 of 3 votes"] = reg(need=2)
    out["no NFCI, 1 of 3 votes"] = reg(need=1)
    out["macro off"] = pd.Series("unknown", index=index)
    return out


def rule(reg: pd.Series, prod: pd.DataFrame, und: pd.DataFrame, target_vol: float = 0.45):
    """The strategy's decision (as in report.curves), with a given quadrant series."""
    vol = np.log(prod).diff().rolling(20, min_periods=15).std() * np.sqrt(252)
    size = (target_vol / vol.clip(lower=0.05)).clip(upper=1.0)
    up = und > und.rolling(200, min_periods=150).mean()
    m21 = und["TQQQ"] / und["TQQQ"].shift(21) - 1

    def fn(d, w):
        q, full = reg.get(d), size.at[d, "TQQQ"]
        E = full if up.at[d, "TQQQ"] else (0.5 * full if q in ("deflation", "goldilocks") and m21.at[d] > 0 else 0.0)
        if q == "stagflation":
            E *= 0.5
        tgt = {"TQQQ": E} if E > 0 else {}
        if E < 0.5 * full:
            if q == "deflation" and up.at[d, "TMF"]:
                tgt["TMF"] = min(0.5, size.at[d, "TMF"])
            if q == "stagflation" and up.at[d, "UGL"]:
                tgt["UGL"] = min(0.5, size.at[d, "UGL"])
        cur = {a: float(x) for a, x in w.items() if x > 1e-6}
        out = {a: (cur.get(a, 0.0) if abs(tgt.get(a, 0.0) - cur.get(a, 0.0)) < 0.1 and tgt.get(a, 0) > 0
                   else tgt.get(a, 0.0)) for a in set(tgt) | set(cur)}
        s = sum(out.values())
        return {a: x / s for a, x in out.items()} if s > 1 else out
    return fn


def _one(job):
    reg, prod, und, cash, tv, k = job
    dates = prod.index[prod.index >= "2006-01-03"]
    return backtest(rule(reg, prod, und, tv), prod, cash, dates, start=dates[k])["nav"]


def interval(diff: pd.Series, block: int = 63, n: int = 4000, seed: int = 1) -> tuple:
    """95% interval of the yearly log-return difference, circular block bootstrap."""
    x = diff.to_numpy()
    rng = np.random.default_rng(seed)
    c = np.concatenate([[0.0], np.cumsum(np.concatenate([x, x[:block]]))])
    st = rng.integers(0, len(x), (n, len(x) // block))
    m = (c[st + block] - c[st]).sum(1) / (st.shape[1] * block) * 252
    return tuple(np.percentile(m, [2.5, 97.5]))


def run(out="reports/macro_letf/nfci_check.csv", workers: int = 5) -> pd.DataFrame:
    d = D.build(1e9)
    prod = d["prod"].rename(columns={s.name: s.product for s in D.SLEEVES})[ASSETS]
    und = d["und"].rename(columns={s.name: s.product for s in D.SLEEVES})[ASSETS]
    R = regimes(D.macro(1e9), prod.index, d["px"]["^VIX"])
    keys = [(tv, name) for tv in (0.45, 0.70) for name in R]
    jobs = [(R[name], prod, und, d["cash"], tv, k) for tv, name in keys for k in range(5)]
    with ProcessPoolExecutor(workers) as ex:
        navs = list(ex.map(_one, jobs, chunksize=2))
    rows, base = [], {}
    days = prod.index[prod.index >= "2006-01-03"][5:]
    for i, (tv, name) in enumerate(keys):
        five = [n.reindex(days) / n.reindex(days).iloc[0] for n in navs[5 * i: 5 * i + 5]]   # five weekday choices
        lr = sum(np.log(n).diff().fillna(0) for n in five) / 5
        base.setdefault(tv, lr)
        st = pd.DataFrame([stats(n, d["rf"]) for n in five])
        same = (R[name].reindex(days) == R["as published (today's file)"].reindex(days)).mean()
        lo, hi = interval(base[tv] - lr) if name != "as published (today's file)" else (0.0, 0.0)
        cut = [lr[:"2016-12-31"], lr["2017-01-01":]]
        rows.append(dict(strategy="macro_trend_tqqq" + ("_aggr" if tv > 0.5 else ""), nfci=name, same_quadrant=same,
                         cagr=st.cagr.mean(), cagr_min=st.cagr.min(), cagr_max=st.cagr.max(), sharpe=st.sharpe.mean(),
                         mdd=st.mdd.mean(), cagr_2006_16=np.exp(cut[0].mean() * 252) - 1,
                         cagr_2017_26=np.exp(cut[1].mean() * 252) - 1,
                         published_minus_this=(base[tv] - lr).mean() * 252, lo95=lo, hi95=hi))
    t = pd.DataFrame(rows)
    if out:
        t.to_csv(out, index=False, float_format="%.4f")
    return t


def engine_navs(strategy="macro_trend_tqqq", start="2011-01-03", names=None) -> pd.DataFrame:
    """The same treatments through the main engine (real ETF prices and fills)."""
    from ..backtest.run import get_context, simulate
    from ..config import CFG
    from ..strategies import macro_letf as S
    ctx = get_context(1e9)
    px = D.prices(1e9)
    R = regimes(D.macro(1e9), ctx.dates, px["^VIX"])
    old, out = S.regime_series, {}
    try:
        for n in names or R:
            S.regime_series = lambda index, n=n: R[n].reindex(index)
            r = simulate(strategy, start, ctx=ctx, verbose=False)
            out[n] = r["ledger"]["nav"] / CFG.nav0
    finally:
        S.regime_series = old
    return pd.DataFrame(out)


def engine_table(navs: pd.DataFrame, rf: pd.Series, start=None) -> pd.DataFrame:
    """CAGR, Sharpe, drawdown and the gap to today's file, with and without the first quarter of 2020."""
    n = navs.loc[start:] if start else navs
    lr = np.log(n).diff().dropna()
    gap = lr.rsub(lr.iloc[:, 0], axis=0)
    covid = (gap.index >= "2020-01-01") & (gap.index <= "2020-03-31")
    rows = {}
    for c in n:
        lo, hi = interval(gap[c]) if c != n.columns[0] else (0.0, 0.0)
        rows[c] = {**stats(n[c] / n[c].iloc[0], rf), "published_minus_this": gap[c].mean() * 252, "lo95": lo, "hi95": hi,
                   "same_without_2020q1": gap[c][~covid].mean() * 252}
    return pd.DataFrame(rows).T


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        print(run().round(3).to_string())
