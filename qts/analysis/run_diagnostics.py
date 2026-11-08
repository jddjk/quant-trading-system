"""Run the full diagnostic suite and save raw results (pickle) + CSV tables.

    python -m qts.analysis.run_diagnostics [--start 2016-01-04] [--out reports/diagnostics]
"""
from __future__ import annotations

import argparse
import pickle
import time
from dataclasses import replace
from pathlib import Path

import pandas as pd

from ..backtest.metrics import benchmarks, perf
from ..backtest.run import get_context
from ..config import REPORTS_DIR
from ..strategies import registry
from ..strategies.decile import DecileStrategy
from .diagnostics import attribution, episode_table, regime_counterfactual, run_variant, summarize_attribution


def variants():
    v1 = registry.get("v1_decile_lgbm")
    v2 = registry.get("v2_residual_robust")
    p2, p1 = v2.p, v1.p
    mk = lambda name, base, **kw: DecileStrategy(name, replace(base, **kw), "")
    return [
        ("v2", v2),
        ("v2 - regime overlay", mk("v2_noregime", p2, use_regime=False)),
        ("v2 - WDRO", mk("v2_nowdro", p2, wdro_eps=0.0)),
        ("v2 - beta cap", mk("v2_nobeta", p2, beta_cap=False)),
        ("v2 - risk penalties (lambda x0.25)", mk("v2_lowrisk", p2, risk_scale=0.25)),
        ("v2 - smoothing", mk("v2_nosmooth", p2, smoothing=False)),
        ("v2 raw target (no IPCA)", mk("v2_raw", p2, target="raw")),
        ("v2 Ledoit-Wolf cov", mk("v2_lw", p2, covariance="ledoit_wolf")),
        ("v2 ACI instead of PID", mk("v2_aci", p2, calibrator="aci")),
        ("v2 pure selection (no regime/beta/WDRO)", mk("v2_pure", p2, use_regime=False, beta_cap=False, wdro_eps=0.0)),
        ("v1", v1),
        ("v1 - regime overlay", mk("v1_noregime", p1, use_regime=False)),
        ("v1 pure selection (no regime/beta)", mk("v1_pure", p1, use_regime=False, beta_cap=False)),
    ]


def main(start="2016-01-04", out=None, only=None):
    out = Path(out or REPORTS_DIR / "diagnostics")
    out.mkdir(parents=True, exist_ok=True)
    ctx = get_context(48)
    results = {}
    for label, strat in variants():
        if only and label not in only:
            continue
        t0 = time.time()
        r = run_variant(ctx, strat, start)
        r["att"] = attribution(r, ctx)
        results[label] = r
        print(f"{label:45s} done in {time.time()-t0:.0f}s  final NAV {r['ledger'].nav.iloc[-1]:,.0f}", flush=True)
    idx = next(iter(results.values()))["ledger"].index
    bm = benchmarks(ctx.md, idx[0], idx[-1])
    rf = ctx.md.bonds.close["SHY"].pct_change().loc[idx[0]:idx[-1]]
    rows = {k: perf(r["ledger"].nav, rf) for k, r in results.items()}
    rows.update({k: perf(bm[k], rf) for k in bm})
    table = pd.DataFrame(rows).T
    table.to_csv(out / "ablations.csv")
    for k in ("v2", "v1"):
        if k in results:
            summarize_attribution(results[k]["att"]).to_csv(out / f"attribution_{k}.csv")
            episode_table(results[k], results[k]["att"], ctx).to_csv(out / f"episodes_{k}.csv", index=False)
    pairs = [("v2", "v2 - regime overlay"), ("v1", "v1 - regime overlay")]
    for a, b in pairs:
        if a in results and b in results:
            regime_counterfactual(results[a], results[b], ctx).to_csv(out / f"regime_spells_{a}.csv", index=False)
    navs = pd.DataFrame({k: r["ledger"].nav for k, r in results.items()}).join(bm * 100_000)
    navs.to_csv(out / "navs.csv")
    with open(out / "_raw.pkl", "wb") as f:
        pickle.dump({k: {kk: v for kk, v in r.items()} for k, r in results.items()}, f)
    print(table[["cagr", "vol", "sharpe", "max_drawdown", "calmar"]].round(3).to_string())
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2016-01-04")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    main(a.start, a.out)
