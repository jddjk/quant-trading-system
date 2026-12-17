"""Wide (date x ticker) research panel built from the shared Context, cached on disk.

Everything a decision at close t may use is indexed at t; forward returns are labels only
(open t+1 -> open t+1+h, the same convention as qts/features/build.py::build_labels).
"""
from __future__ import annotations

import pickle
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..config import CACHE_DIR

CACHE = CACHE_DIR / "research_panel.pkl"
HORIZONS = (5, 20, 60)


@dataclass
class ResearchPanel:
    dates: pd.DatetimeIndex
    tickers: list
    sig: dict              # feature name -> DataFrame (date x ticker), cross-sectional rank in [-1, 1]
    ctxf: pd.DataFrame     # market-context features per date (raw values)
    regime: pd.Series      # bull / transition / shock per date
    open_: pd.DataFrame    # stock opens (adjusted)
    vol20: pd.DataFrame    # 20d daily vol (raw)
    fwd: dict              # h -> forward return (open t+1 -> open t+1+h), raw
    fwd_ex: dict           # h -> forward excess return (minus cross-sectional mean)
    etf_open: pd.DataFrame # SPY, QQQ, SHY, IEF, TLT, TQQQ ... opens (adjusted)
    built: float = 0.0


def build_panel(max_age_h: float = 24 * 30, rebuild: bool = False) -> ResearchPanel:
    if CACHE.exists() and not rebuild:
        with open(CACHE, "rb") as f:
            p = pickle.load(f)
        if time.time() - p.built < max_age_h * 3600:
            return p
    from ..backtest.run import get_context
    p = panel_from_context(get_context(max_age_h))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE, "wb") as f:
        pickle.dump(p, f)
    return p


def panel_from_context(ctx) -> ResearchPanel:
    md = ctx.md
    X = ctx.X
    stock_cols = [c for c in X.columns if not c.startswith("mkt_")]
    sig = {c: X[c].unstack("ticker") for c in stock_cols}
    dates = sig[stock_cols[0]].index
    tickers = list(sig[stock_cols[0]].columns)
    ctxf = X[[c for c in X.columns if c.startswith("mkt_")]].groupby(level="date").first().reindex(dates)
    o = md.stocks.open.reindex(index=dates, columns=tickers)
    fwd, fwd_ex = {}, {}
    for h in HORIZONS:
        f = o.shift(-(h + 1)) / o.shift(-1) - 1
        fwd[h] = f
        fwd_ex[h] = f.sub(f.mean(axis=1), axis=0)
    etfs = pd.concat([md.bonds.open, md.extra.open if md.extra is not None else pd.DataFrame()], axis=1)
    etfs = etfs.loc[:, ~etfs.columns.duplicated()].reindex(dates)
    return ResearchPanel(dates, tickers, sig, ctxf, ctx.regime.regime.reindex(dates), o,
                         ctx.vol20.reindex(index=dates, columns=tickers), fwd, fwd_ex, etfs, time.time())


def row_rank_corr(a: pd.DataFrame, b: pd.DataFrame, min_n: int = 20) -> pd.Series:
    """Per-date Spearman correlation between two date x ticker frames (pairwise complete)."""
    m = a.notna() & b.notna()
    ra = a.where(m).rank(axis=1)
    rb = b.where(m).rank(axis=1)
    ra = ra.sub(ra.mean(axis=1), axis=0)
    rb = rb.sub(rb.mean(axis=1), axis=0)
    num = (ra * rb).sum(axis=1)
    den = np.sqrt((ra ** 2).sum(axis=1) * (rb ** 2).sum(axis=1))
    out = num / den.replace(0, np.nan)
    return out.where(m.sum(axis=1) >= min_n)
