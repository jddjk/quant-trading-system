"""Confirm the research simulator with the real Engine (open fills, spread + impact, Toss 0.25% commission).

    python -m qts.research.engine_check      -> reports/stacking/engine_results.csv, engine_navs.csv
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

from ..analysis.diagnostics import run_variant
from ..backtest.metrics import benchmarks, perf
from ..backtest.run import get_context
from ..strategies.stacking import StackingStrategy, StackParams
from .oracle import OUT, START
from .run_stacking import HOLDOUT, MOMENTUM_TREND, SELECT


def engine_candidates():
    S, P = StackingStrategy, StackParams
    return [
        ("T2 regime IC tilt 60d", S("stack_t2", P(stacker="ic_regime"))),
        ("T4 regime IC tilt 60d, strong", S("stack_t4", P(stacker="ic_regime", tilt=2.0))),
        ("S3-60 regime IC top-15 60d", S("stack_s360", P(stacker="ic_regime", weighting="equal", k=15))),
        ("T1 IC tilt 60d (no regime)", S("stack_t1", P(stacker="ic"))),
        ("T9 momentum+trend tilt 60d (in-sample pick)", S("stack_t9", P(stacker=f"equal:{MOMENTUM_TREND}"))),
    ]


def main():
    ctx = get_context(24 * 30)
    rows, navs = {}, {}
    for label, strat in engine_candidates():
        t0 = time.time()
        r = run_variant(ctx, strat, START, commission=0.0025)
        navs[label] = r["ledger"].nav
        tr = r["trades"]
        tr = tr[tr.side.isin(["BUY", "SELL"])] if len(tr) else tr
        yrs = len(r["ledger"]) / 252
        rows[label] = dict(turnover=(tr.shares.abs() * tr.price).sum() / r["ledger"].nav.mean() / yrs,
                           cost_drag=tr.cost.sum() / r["ledger"].nav.mean() / yrs)
        print(f"{label:45s} {time.time()-t0:5.0f}s NAV {r['ledger'].nav.iloc[-1]:,.0f}", flush=True)
    navs = pd.DataFrame(navs)
    bm = benchmarks(ctx.md, navs.index[0], navs.index[-1]) * 100_000
    navs = navs.join(bm[["EW universe", "QQQ", "SPY"]])
    rf = ctx.md.bonds.close["SHY"].pct_change().loc[navs.index[0]:]
    ewr = navs["EW universe"].pct_change()
    for k in navs:
        full, sel, ho = perf(navs[k], rf), perf(navs[k].loc[SELECT[0]:SELECT[1]], rf), perf(navs[k].loc[HOLDOUT[0]:], rf)
        act = (navs[k].pct_change() - ewr).dropna()
        ir = lambda x: x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else np.nan
        rows.setdefault(k, {}).update({
            "cagr": full["cagr"], "vol": full["vol"], "sharpe": full["sharpe"], "mdd": full["max_drawdown"],
            "sharpe 2013-20": sel["sharpe"], "sharpe 2021-26": ho["sharpe"], "cagr 2021-26": ho["cagr"],
            "mdd 2021-26": ho["max_drawdown"], "IR vs EW 2013-20": ir(act.loc[SELECT[0]:SELECT[1]]),
            "IR vs EW 2021-26": ir(act.loc[HOLDOUT[0]:])})
    table = pd.DataFrame(rows).T
    table.to_csv(OUT / "engine_results.csv")
    navs.to_csv(OUT / "engine_navs.csv")
    yearly = navs.resample("YE").last().pct_change()
    yearly.iloc[0] = navs.resample("YE").last().iloc[0] / navs.iloc[0] - 1
    yearly.index = yearly.index.year
    yearly.T.to_csv(OUT / "engine_yearly.csv")
    pd.set_option("display.width", 250)
    print(table.round(3).to_string())
    print(yearly.T.round(3).to_string())


if __name__ == "__main__":
    main()
