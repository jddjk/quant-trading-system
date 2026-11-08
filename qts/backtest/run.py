"""Walk-forward backtests for any registered strategy, and multi-strategy comparison."""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import CFG, REPORTS_DIR
from ..data.store import load_market_data
from ..engine import Context, Engine
from ..strategies import registry
from .metrics import benchmarks, decile_monotonicity, perf
from .report import SERIES, equity_chart, fmt_stats, write_backtest_report

_CTX_CACHE: dict = {}


def get_context(max_age_h: float = 12.0) -> Context:
    if "ctx" not in _CTX_CACHE:
        _CTX_CACHE["ctx"] = Context.build(load_market_data(max_age_h=max_age_h))
    return _CTX_CACHE["ctx"]


def simulate(strategy_name: str, start: str, end: str | None = None, ctx: Context | None = None,
             verbose: bool = True) -> dict:
    ctx = ctx or get_context()
    md = ctx.md
    dates = ctx.dates[(ctx.dates >= start) & ((ctx.dates <= end) if end else True)]
    strat = registry.get(strategy_name).bind(ctx, "walkforward", first_test_pos=ctx.pos[dates[0]])
    eng = Engine(ctx, strat, mode="adjusted")
    t0 = time.time()
    for i, d in enumerate(dates):
        eng.step(d)
        if verbose and i % 250 == 0:
            print(f"[{strategy_name}] {d.date()} nav={eng.ledger[-1]['nav']:,.0f} regime={eng.ledger[-1]['regime']}")
    if verbose:
        print(f"[{strategy_name}] loop {time.time()-t0:.0f}s")
    led = pd.DataFrame(eng.ledger).set_index("date")
    trades = pd.DataFrame(eng.trades)
    rf = md.bonds.close["SHY"].pct_change().loc[dates[0]:dates[-1]]
    tr = trades.loc[trades.side.isin(["BUY", "SELL"])] if len(trades) else trades
    traded = (tr.shares.abs() * tr.price).sum() if len(tr) else 0.0
    yrs = len(led) / 252
    extra = dict(annual_turnover=traded / led.nav.mean() / yrs,
                 cost_drag_pa=(tr.cost.sum() if len(tr) else 0.0) / led.nav.mean() / yrs,
                 regime_share=led.regime.value_counts(normalize=True).to_dict())
    res = dict(name=strategy_name, ledger=led, trades=trades, extra=extra, decisions=eng.decisions,
               fingerprint=strat.fingerprint(), description=strat.description, rf=rf)
    if eng.pred_log:
        mono, ic = decile_monotonicity(pd.concat(eng.pred_log), ctx.y)
        res.update(mono=mono, ic=ic)
        extra.update(ic_mean=ic.mean(),
                     ic_t=ic.mean() / ic.std() * np.sqrt(len(ic) / (CFG.horizon / CFG.rebalance_every)))
    cal = getattr(strat, "cal", None)
    if cal is not None:
        extra["calibration_coverage"] = cal.coverage
    return res


def run_backtest(start: str = "2016-01-04", end: str | None = None, out_dir=None,
                 strategy: str = "v1_decile_lgbm") -> dict:
    ctx = get_context()
    res = simulate(strategy, start, end, ctx)
    led = res["ledger"]
    bm = benchmarks(ctx.md, led.index[0], led.index[-1])
    navs = pd.concat([led["nav"] / CFG.nav0, bm], axis=1).rename(columns={"nav": "Strategy"})
    res["navs"] = navs
    res["stats"] = pd.DataFrame({k: perf(navs[k], res["rf"]) for k in navs}).T
    out = Path(out_dir) if out_dir else REPORTS_DIR / strategy
    if "mono" in res:
        res["extra"]["aci_coverage"] = res["extra"].get("calibration_coverage", float("nan"))
        write_backtest_report(res, out)
    else:
        out.mkdir(parents=True, exist_ok=True)
        equity_chart(navs, led["regime"], out / "backtest_equity.png", f"{strategy} backtest")
        (out / "BACKTEST.md").write_text(f"# {strategy}\n\n![equity](backtest_equity.png)\n\n{fmt_stats(res['stats'])}\n")
        print(res["stats"].round(3).to_string())
    return res


def compare(strategies: list[str], start: str = "2016-01-04", end: str | None = None, out_dir=None) -> pd.DataFrame:
    """Run several strategies over the same period and write a leaderboard."""
    ctx = get_context()
    out = Path(out_dir) if out_dir else REPORTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    navs, rows, rf = {}, {}, None
    for s in strategies:
        r = simulate(s, start, end, ctx)
        navs[s] = r["ledger"]["nav"] / CFG.nav0
        rf = r["rf"]
        st = perf(navs[s], rf)
        st.update({k: v for k, v in r["extra"].items() if k != "regime_share"})
        rows[s] = st
    idx = next(iter(navs.values())).index
    bm = benchmarks(ctx.md, idx[0], idx[-1])
    for b in bm:
        rows[b] = perf(bm[b], rf)
    table = pd.DataFrame(rows).T
    allnav = pd.concat([pd.DataFrame(navs), bm], axis=1)
    palette = ["#2a78d6", "#008300", "#6250d6", "#e34948"]
    for i, s in enumerate(strategies):
        SERIES.setdefault(s, palette[i % len(palette)])
    equity_chart(allnav, None, out / "compare_equity.png", f"Strategy comparison {idx[0].date()} to {idx[-1].date()}")
    cols = ["cagr", "vol", "sharpe", "max_drawdown", "calmar", "annual_turnover", "ic_mean"]
    md = ["# Strategy comparison (walk-forward backtest, net of costs)", "",
          f"Period: {idx[0].date()} to {idx[-1].date()}. Same data, costs and execution model for every row.", "",
          "![compare](compare_equity.png)", "",
          "| Strategy | CAGR | Vol | Sharpe | Max DD | Calmar | Turnover/yr | IC |", "|---|---|---|---|---|---|---|---|"]
    for k, r in table.sort_values("sharpe", ascending=False).iterrows():
        f = lambda c, pct=False: ("" if c not in r or pd.isna(r[c]) else (f"{r[c]*100:.1f}%" if pct else f"{r[c]:.2f}"))
        md.append(f"| {k} | {f('cagr', 1)} | {f('vol', 1)} | {f('sharpe')} | {f('max_drawdown', 1)} | {f('calmar')} "
                  f"| {f('annual_turnover')} | {f('ic_mean')} |")
    md += ["", "IC is measured against raw-return deciles; for residual-target strategies (v2) it is not a "
           "like-for-like number.", "", "Re-running on a fresh data download moved Sharpe ratios by up to ~0.1 (vendor price revisions change the trained trees); treat differences smaller than that as noise.", "", "Backtests are biased upward (hindsight universe, design choices made knowing history). "
           "Use them to rank ideas; trust the forward paper accounts in `paper/` for the verdict."]
    (out / "COMPARE.md").write_text("\n".join(md) + "\n")
    table.to_csv(out / "compare_stats.csv")
    allnav.to_csv(out / "compare_navs.csv")
    print(table[[c for c in cols if c in table]].round(3).to_string())
    return table
