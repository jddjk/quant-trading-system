"""Hindsight checks for the stacking results: drop names listed after 2015, and drop the 2024 boom year.

    python -m qts.research.robustness        -> reports/stacking/robustness.csv
"""
from __future__ import annotations

import copy

import numpy as np
import pandas as pd

from ..backtest.metrics import perf
from .oracle import OUT, START
from .panel import ResearchPanel, build_panel
from .sim import open_returns, simulate
from .stacking import Spec, run_spec

SPECS = [Spec("T2 regime IC tilt 60d", stacker="ic_regime", weighting="tilt", H=60, every=60),
         Spec("T1 IC tilt 60d (no regime)", stacker="ic", weighting="tilt", H=60, every=60),
         Spec("S3-60 regime IC top-15 60d", stacker="ic_regime", H=60, every=60)]


def restrict(P: ResearchPanel, names: list[str]) -> ResearchPanel:
    Q = copy.copy(P)
    Q.sig = {k: v[names] for k, v in P.sig.items()}
    Q.fwd = {h: v[names] for h, v in P.fwd.items()}
    Q.fwd_ex = {h: v[names].sub(v[names].mean(axis=1), axis=0) for h, v in P.fwd.items()}
    Q.open_, Q.vol20, Q.tickers = P.open_[names], P.vol20[names], names
    return Q


def _ir(x: pd.Series) -> float:
    x = x.dropna()
    return x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else np.nan


def main():
    P = build_panel()
    first = P.open_.apply(lambda s: s.first_valid_index())
    pre = [t for t in P.tickers if first[t] is not None and first[t] < pd.Timestamp("2015-01-01")]
    etf = open_returns(P.etf_open)
    rf = etf["SHY"].fillna(0.0)
    rows = {}
    for tag, Q in (("all 100 names", P), (f"listed before 2015 ({len(pre)} names)", restrict(P, pre))):
        oo = pd.concat([open_returns(Q.open_), etf[["SHY"]]], axis=1)
        d = Q.dates[Q.dates >= START][::20]
        ew = pd.DataFrame(1.0, index=d, columns=Q.tickers).where(Q.sig["ret5"].loc[d].notna(), 0.0)
        navs = {"EW universe": simulate(ew.div(ew.sum(axis=1), axis=0), oo, rf, start=START)["nav"]}
        for sp in SPECS:
            T, _ = run_spec(sp, Q, sorted(Q.sig), START, {}, {}, Q.open_.pct_change(fill_method=None))
            navs[sp.name] = simulate(T, oo, rf, start=START)["nav"]
        N = pd.DataFrame(navs)
        ewr = N["EW universe"].pct_change()
        for k in N:
            r = N[k].pct_change()
            ho = r.loc["2021":]
            ho_x = ho[ho.index.year != 2024]
            act = r - ewr
            rows[(tag, k)] = {
                "sharpe 2021-26": perf(N[k].loc["2021":], rf)["sharpe"],
                "cagr 2021-26": perf(N[k].loc["2021":], rf)["cagr"],
                "sharpe 2021-26 ex-2024": _ir(ho_x - rf.reindex(ho_x.index)),
                "IR vs EW 2013-20": _ir(act.loc["2013":"2020"]) if k != "EW universe" else np.nan,
                "IR vs EW 2021-26": _ir(act.loc["2021":]) if k != "EW universe" else np.nan,
                "IR vs EW 2021-26 ex-2024": _ir(act.loc["2021":][act.loc["2021":].index.year != 2024])
                if k != "EW universe" else np.nan}
    out = pd.DataFrame(rows).T
    out.index.names = ["universe", "strategy"]
    out.to_csv(OUT / "robustness.csv")
    print(out.round(2).to_string())


if __name__ == "__main__":
    main()
