"""Fast portfolio simulator for research screening (the Engine stays the authority for final numbers).

Targets decided at the close of day t are filled at the open of t+1; the portfolio then earns open-to-open
returns, weights drift between rebalances, uninvested weight earns the SHY return. Costs per unit of
traded weight: Toss commission (0.25%) + ~3 bp spread/impact for liquid large caps and ETFs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..backtest.metrics import perf

TOSS_COST = 0.0025 + 0.0003


def open_returns(opens: pd.DataFrame) -> pd.DataFrame:
    """Return from the open of day d to the open of day d+1, indexed by d."""
    return opens.shift(-1) / opens - 1


def simulate(targets: pd.DataFrame, oo: pd.DataFrame, rf: pd.Series, start=None, end=None,
             cost: float = TOSS_COST) -> dict:
    """targets: decision date x asset weights (rows need not sum to 1; the rest is cash).
    oo: open-to-open returns (date x asset) covering every asset in targets."""
    cols = list(targets.columns)
    R = oo.reindex(columns=cols)
    dates = R.loc[start:end].index
    Rv = np.nan_to_num(R.loc[dates].to_numpy(dtype=float))
    rfv = np.nan_to_num(rf.reindex(dates).to_numpy(dtype=float))
    T = targets.reindex(columns=cols).fillna(0.0)
    tpos = {d: i for i, d in enumerate(T.index)}
    Tv = T.to_numpy(dtype=float)
    w = np.zeros(len(cols))
    nav, navs, traded, pend = 1.0, np.empty(len(dates)), 0.0, None
    for i, d in enumerate(dates):
        if pend is not None:
            tw = Tv[pend]
            dw = np.abs(tw - w).sum()
            traded += dw
            nav *= 1 - dw * cost
            w = tw.copy()
            pend = None
        r = Rv[i]
        port = float(w @ r) + (1 - w.sum()) * rfv[i]
        nav *= 1 + port
        if 1 + port > 0:
            w = w * (1 + r) / (1 + port)
        navs[i] = nav
        if d in tpos:
            pend = tpos[d]
    nav_s = pd.Series(navs, index=dates)
    yrs = len(dates) / 252
    out = perf(nav_s, rf)
    out["turnover"] = traded / yrs if yrs else np.nan
    out["avg_gross"] = float(T.sum(axis=1).mean())
    return dict(nav=nav_s, stats=out)


def top_k_weights(score: pd.DataFrame, k: int, dates) -> pd.DataFrame:
    """Equal weight in the top-k names by score on each decision date."""
    s = score.loc[dates]
    rk = s.rank(axis=1, ascending=False, method="first")
    return (rk <= k).astype(float).div(k).where(s.notna(), 0.0)


def hysteresis_weights(score: pd.DataFrame, k: int, k_exit: int, dates) -> pd.DataFrame:
    """Buy the top-k; keep a holding until it drops below rank k_exit (a no-trade band that cuts turnover)."""
    held: set = set()
    rows = []
    for d in dates:
        s = score.loc[d].dropna()
        rk = s.rank(ascending=False, method="first")
        held = {t for t in held if t in rk.index and rk[t] <= k_exit}
        for t in rk.sort_values().index:
            if len(held) >= k:
                break
            held.add(t)
        rows.append(pd.Series({t: 1.0 / len(held) for t in held}, name=d) if held else pd.Series(name=d, dtype=float))
    return pd.DataFrame(rows).reindex(columns=score.columns).fillna(0.0)


def summary_row(res: dict, nav_start=None) -> dict:
    s = res["stats"]
    return {k: s.get(k) for k in ("cagr", "vol", "sharpe", "max_drawdown", "calmar", "turnover", "avg_gross")}
