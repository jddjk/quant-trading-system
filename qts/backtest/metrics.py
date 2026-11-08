"""Performance metrics + benchmark construction."""
from __future__ import annotations

import numpy as np
import pandas as pd


def perf(nav: pd.Series, rf_daily: pd.Series | None = None) -> dict:
    nav = nav.dropna()
    r = nav.pct_change().dropna()
    if len(r) < 2:
        return {}
    yrs = len(r) / 252
    cagr = (nav.iloc[-1] / nav.iloc[0]) ** (1 / yrs) - 1 if yrs > 0 else np.nan
    ex = r - (rf_daily.reindex(r.index).fillna(0) if rf_daily is not None else 0)
    vol = r.std() * np.sqrt(252)
    sharpe = ex.mean() / ex.std() * np.sqrt(252) if ex.std() > 0 else np.nan
    dn = ex[ex < 0].std() * np.sqrt(252)
    dd = nav / nav.cummax() - 1
    mdd = dd.min()
    return {"total_return": nav.iloc[-1] / nav.iloc[0] - 1, "cagr": cagr, "vol": vol, "sharpe": sharpe,
            "sortino": ex.mean() * 252 / dn if dn > 0 else np.nan, "max_drawdown": mdd,
            "calmar": cagr / abs(mdd) if mdd < 0 else np.nan, "days": len(r)}


def benchmarks(md, start, end) -> pd.DataFrame:
    """Total-return benchmark NAVs (start = 1): SPY, QQQ, 60/40 (SPY/IEF, monthly rebal), EW universe."""
    c = md.context.close.loc[start:end]
    out = pd.DataFrame(index=c.index)
    out["SPY"] = c["SPY"] / c["SPY"].iloc[0]
    out["QQQ"] = c["QQQ"] / c["QQQ"].iloc[0]
    r = c[["SPY", "IEF"]].pct_change().fillna(0)
    nav, w, vals = 1.0, np.array([0.6, 0.4]), []
    month = None
    for d, row in r.iterrows():
        if month != d.month:
            w, month = np.array([0.6, 0.4]), d.month
        g = w * (1 + row.values)
        nav *= g.sum()
        w = g / g.sum()
        vals.append(nav)
    out["60/40"] = vals
    sr = md.stocks.close.loc[start:end].pct_change(fill_method=None)
    elig = md.stocks.close.notna().cumsum().loc[start:end] >= 260
    ew = sr.where(elig.shift(1, fill_value=False)).mean(axis=1).fillna(0)
    out["EW universe"] = (1 + ew).cumprod()
    return out


def decile_monotonicity(pred: pd.DataFrame, y: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Realised mean forward excess return by predicted-mu decile, and per-date Spearman IC."""
    d = pred.set_index(["date"], append=True).swaplevel().rename_axis(["date", "ticker"])
    d = d[["mu"]].join(y[["fwd_ex", "z"]], how="inner")
    d["q"] = d.groupby(level=0)["mu"].transform(lambda s: np.floor(s.rank(pct=True, method="first") * 10 - 1e-9))
    mono = d.groupby("q")["fwd_ex"].mean()
    ic = d.groupby(level=0).apply(lambda g: g["mu"].corr(g["z"], method="spearman"))
    return mono, ic
