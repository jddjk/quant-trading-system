"""Experiment B: the stock-level stacker of qts/research with macro regimes instead of market regimes.

The regime-conditional IC stacker (T2) weights 38 stock signals by their IC measured on past days in the
current market state (bull / transition / shock from price trend and volatility). Here the state is the
current global-macro cluster (k-means on the causal PCA of the 95 macro signals, see learners.cluster).

    python -m qts.gmacro.equity_regime [--out DIR]   -> equity_regime.csv
"""
from __future__ import annotations

import argparse
import copy
import warnings

import numpy as np
import pandas as pd

from ..config import REPORTS_DIR


def macro_regime_labels(dates: pd.DatetimeIndex, n_clusters: int = 6) -> pd.Series:
    from . import learners as L
    from .data import build
    from .signals import asset_signals, macro_signals
    md = build()
    g = L.make_grid(md, macro_signals(md)[1], asset_signals(md), 60)
    _, lab = L.cluster(g, n_clusters=n_clusters, return_labels=True)
    s = pd.Series([f"macro{x}" if x >= 0 else "none" for x in lab], index=g.dates)
    return s.reindex(s.index.union(dates)).ffill().reindex(dates).fillna("none")


def main(argv=None):
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPORTS_DIR / "gmacro"))
    a = ap.parse_args(argv)
    from pathlib import Path

    from ..backtest.metrics import perf
    from ..research.oracle import START
    from ..research.panel import build_panel
    from ..research.robustness import _ir, restrict
    from ..research.sim import open_returns, simulate
    from ..research.stacking import Spec, run_spec
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    P = build_panel()
    lab = {k: macro_regime_labels(P.dates, k) for k in (4, 6)}
    first = P.open_.apply(lambda s: s.first_valid_index())
    pre = [t for t in P.tickers if first[t] is not None and first[t] < pd.Timestamp("2015-01-01")]
    etf = open_returns(P.etf_open)
    rf = etf["SHY"].fillna(0.0)
    specs = [("T1 IC tilt (no regime)", "ic", None), ("T2 market regime", "ic_regime", None),
             ("T2 macro regime k=4", "ic_regime", 4), ("T2 macro regime k=6", "ic_regime", 6)]
    rows = {}
    for tag, Q in (("all names", P), (f"listed before 2015 ({len(pre)})", restrict(P, pre))):
        oo = pd.concat([open_returns(Q.open_), etf[["SHY"]]], axis=1)
        d = Q.dates[Q.dates >= START][::20]
        ew = pd.DataFrame(1.0, index=d, columns=Q.tickers).where(Q.sig["ret5"].loc[d].notna(), 0.0)
        navs = {"EW universe": simulate(ew.div(ew.sum(axis=1), axis=0), oo, rf, start=START)["nav"]}
        for name, stacker, k in specs:
            R = copy.copy(Q)
            if k:
                R.regime = lab[k]
            T, _ = run_spec(Spec(name, stacker=stacker, weighting="tilt", H=60, every=60), R, sorted(R.sig), START,
                            {}, {}, R.open_.pct_change(fill_method=None))
            navs[name] = simulate(T, oo, rf, start=START)["nav"]
            print(f"[equity_regime] {tag} / {name} done", flush=True)
        N = pd.DataFrame(navs)
        ewr = N["EW universe"].pct_change()
        for k_ in N:
            r = N[k_].pct_change()
            act = r - ewr
            rows[(tag, k_)] = {"sharpe 2013-20": perf(N[k_].loc[:"2020"], rf)["sharpe"],
                               "sharpe 2021-26": perf(N[k_].loc["2021":], rf)["sharpe"],
                               "IR vs EW 2013-20": _ir(act.loc[:"2020"]) if k_ != "EW universe" else np.nan,
                               "IR vs EW 2021-26": _ir(act.loc["2021":]) if k_ != "EW universe" else np.nan}
    res = pd.DataFrame(rows).T
    res.index.names = ["universe", "strategy"]
    res.to_csv(out / "equity_regime.csv")
    print(res.round(2).to_string())


if __name__ == "__main__":
    main()
