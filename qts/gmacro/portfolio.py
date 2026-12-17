"""Turn cross-asset scores into target weights; benchmarks on the same universe and schedule."""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..research.sim import simulate
from .catalog import CASH
from .learners import STEP, Grid

LIVE = "2008-01-01"


def rebalance_rows(g: Grid, every: int, live: str = LIVE) -> np.ndarray:
    first = int(np.searchsorted(g.dates, pd.Timestamp(live)))
    return np.arange(first, len(g.dates), max(1, every // STEP))


def base_weights(g: Grid, i: int, kind: str = "invvol") -> np.ndarray:
    m = g.elig[i]
    w = np.zeros(len(g.assets))
    if kind == "ew":
        w[m] = 1.0
    else:
        w[m] = 1.0 / np.maximum(g.vol[i, m], 0.02)
    return w / w.sum() if w.sum() > 0 else w


def targets(g: Grid, score: np.ndarray | None, every: int, tilt: float = 1.0, topk: int | None = None,
            base: str = "invvol", cash: bool = False, live: str = LIVE) -> pd.DataFrame:
    """score: rows x assets in cross-sectional z units (None = base portfolio only).

    tilt: w ~ base * max(0, 1 + tilt * z).  topk: base weights over the k best scores.
    cash: SHY joins the cross-section with score -mean(risky scores) and an average base weight, so a
    uniformly bearish stack moves money to cash."""
    rows = rebalance_rows(g, every, live)
    cols = list(g.assets) + [CASH]
    out = np.zeros((len(rows), len(cols)))
    for r, i in enumerate(rows):
        b = base_weights(g, i, base)
        m = b > 0
        if m.sum() == 0:
            out[r, -1] = 1.0
            continue
        z = np.zeros(len(g.assets)) if score is None else np.nan_to_num(score[i])
        bb = np.append(b, b[m].mean() if cash else 0.0)
        zz = np.append(z, -z[m].mean() if cash else 0.0)
        mm = np.append(m, cash)
        if topk:
            k = min(topk, int(mm.sum()))
            idx = np.where(mm)[0]
            best = idx[np.argsort(-zz[idx])[:k]]
            w = np.zeros(len(cols))
            w[best] = bb[best]
        else:
            w = bb * np.maximum(0.0, 1.0 + tilt * zz) * mm
        out[r] = w / w.sum() if w.sum() > 0 else np.eye(len(cols))[-1]
    return pd.DataFrame(out, index=g.dates[rows], columns=cols)


def benchmark_targets(g: Grid, trend200: pd.DataFrame, every: int = 20) -> dict[str, pd.DataFrame]:
    rows = rebalance_rows(g, every)
    cols = list(g.assets) + [CASH]
    d = g.dates[rows]

    def frame(fn):
        return pd.DataFrame([fn(i) for i in rows], index=d, columns=cols)

    def one(weights: dict):
        return lambda i: np.array([weights.get(c, 0.0) for c in cols])

    def rp_trend(i):
        b = base_weights(g, i)
        up = trend200.reindex(index=[g.dates[i]], columns=g.assets).to_numpy()[0] > 0
        w = np.append(b * up, 0.0)
        w[-1] = 1.0 - w.sum()
        return w

    return {
        "SPY buy&hold": frame(one({"SPY": 1.0})).iloc[:1],
        "60/40 SPY/IEF": frame(one({"SPY": 0.6, "IEF": 0.4})),
        "EW all assets": frame(lambda i: np.append(base_weights(g, i, "ew"), 0.0)),
        "Risk parity (inv vol)": frame(lambda i: np.append(base_weights(g, i), 0.0)),
        "Risk parity + trend filter": frame(rp_trend),
    }


def run(t: pd.DataFrame, oo: pd.DataFrame, rf: pd.Series, start=LIVE, end=None) -> dict:
    return simulate(t, oo, rf, start=start, end=end)


def period_stats(nav: pd.Series, rf: pd.Series, bench_nav: pd.Series | None, periods: dict) -> dict:
    out = {}
    r = nav.pct_change()
    rb = bench_nav.pct_change() if bench_nav is not None else None
    for p, (a, b) in periods.items():
        x = r.loc[a:b].dropna()
        if len(x) < 60:
            continue
        ex = x - rf.reindex(x.index).fillna(0)
        v = nav.loc[a:b]
        yrs = len(x) / 252
        out[f"sharpe_{p}"] = ex.mean() / ex.std() * np.sqrt(252)
        out[f"cagr_{p}"] = (v.iloc[-1] / v.iloc[0]) ** (1 / yrs) - 1
        out[f"vol_{p}"] = x.std() * np.sqrt(252)
        out[f"mdd_{p}"] = (v / v.cummax() - 1).min()
        if rb is not None:
            d = (x - rb.reindex(x.index)).dropna()
            out[f"ir_{p}"] = d.mean() / d.std() * np.sqrt(252) if d.std() > 0 else np.nan
    return out
