"""Walk-forward backtest: quarterly purged retraining, weekly rebalancing."""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

from ..config import CFG, REPORTS_DIR
from ..data.store import load_market_data
from ..engine import Context, Engine
from ..validation import walk_forward_schedule
from .metrics import benchmarks, decile_monotonicity, perf
from .report import write_backtest_report


class WalkForwardModels:
    def __init__(self, ctx: Context, first_test_pos: int):
        self.ctx = ctx
        self.sched = list(walk_forward_schedule(ctx.dates, first_test_pos, CFG.retrain_every,
                                                CFG.horizon, CFG.embargo))
        self.cache = {}

    def __call__(self, date):
        cur = None
        for train_end, ts, te in self.sched:
            if ts <= date:
                cur = (train_end, ts)
        if cur is None:
            return None
        if cur not in self.cache:
            t0 = time.time()
            self.cache.clear()
            self.cache[cur] = self.ctx.train_model(self.ctx.pos[cur[0]])
            print(f"  [model] trained through {cur[0].date()} for test from {cur[1].date()} ({time.time()-t0:.0f}s)")
        return self.cache[cur]


def run_backtest(start: str = "2016-01-01", end: str | None = None, out_dir=None) -> dict:
    md = load_market_data()
    ctx = Context.build(md)
    dates = ctx.dates[(ctx.dates >= start) & ((ctx.dates <= end) if end else True)]
    first = ctx.pos[dates[0]]
    eng = Engine(ctx, WalkForwardModels(ctx, first), mode="adjusted")
    t0 = time.time()
    for i, d in enumerate(dates):
        eng.step(d)
        if i % 250 == 0:
            print(f"{d.date()} nav={eng.ledger[-1]['nav']:,.0f} regime={eng.ledger[-1]['regime']}")
    print(f"backtest loop {time.time()-t0:.0f}s")
    led = pd.DataFrame(eng.ledger).set_index("date")
    trades = pd.DataFrame(eng.trades)
    bm = benchmarks(md, dates[0], dates[-1])
    rf = md.bonds.close["SHY"].pct_change().loc[dates[0]:dates[-1]]
    navs = pd.concat([led["nav"] / CFG.nav0, bm], axis=1).rename(columns={"nav": "Strategy"})
    stats = pd.DataFrame({k: perf(navs[k], rf) for k in navs}).T
    pred = pd.concat(eng.pred_log)
    mono, ic = decile_monotonicity(pred, ctx.y)
    turnover = trades.loc[trades.side.isin(["BUY", "SELL"])]
    traded = (turnover.shares.abs() * turnover.price).sum()
    yrs = len(led) / 252
    extra = dict(annual_turnover=traded / led.nav.mean() / yrs, cost_drag_pa=turnover.cost.sum() / led.nav.mean() / yrs,
                 ic_mean=ic.mean(), ic_t=ic.mean() / ic.std() * np.sqrt(len(ic) / (CFG.horizon / CFG.rebalance_every)),
                 aci_coverage=eng.aci.coverage, regime_share=led.regime.value_counts(normalize=True).to_dict())
    res = dict(ledger=led, trades=trades, navs=navs, stats=stats, mono=mono, ic=ic, extra=extra,
               decisions=eng.decisions)
    write_backtest_report(res, out_dir or REPORTS_DIR)
    return res
