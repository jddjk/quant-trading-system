"""Evaluate candidate strategies: full period, sub-periods, calendar years and a parameter grid.

    python -m qts.analysis.evaluate --set v3 [--out reports/v3_eval]
"""
from __future__ import annotations

import argparse
import re
import pickle
import time
from dataclasses import replace
from pathlib import Path

import pandas as pd

from ..backtest.metrics import benchmarks, perf
from ..backtest.run import get_context
from ..config import REPORTS_DIR
from ..strategies import registry
from .diagnostics import attribution, run_variant, summarize_attribution

PERIODS = [("2016-01-04", "2020-12-31"), ("2021-01-01", None)]


def period_stats(nav: pd.Series, rf: pd.Series) -> dict:
    out = {}
    for a, b in PERIODS:
        s = nav.loc[a:b] if b else nav.loc[a:]
        p = perf(s, rf)
        tag = f"{a[:4]}-{(b or str(nav.index[-1].date()))[:4]}"
        out[f"cagr {tag}"] = p.get("cagr")
        out[f"sharpe {tag}"] = p.get("sharpe")
        out[f"mdd {tag}"] = p.get("max_drawdown")
    return out


def evaluate(cands: list[tuple[str, object]], start="2016-01-04", out=None, attrib=True, commission: float = 0.0):
    out = Path(out or REPORTS_DIR / "eval")
    out.mkdir(parents=True, exist_ok=True)
    ctx = get_context(48)
    res, rows = {}, {}
    for label, strat in cands:
        t0 = time.time()
        r = run_variant(ctx, strat, start, commission=commission)
        res[label] = r
        print(f"{label:40s} {time.time()-t0:5.0f}s NAV {r['ledger'].nav.iloc[-1]:,.0f}", flush=True)
    idx = next(iter(res.values()))["ledger"].index
    bm = benchmarks(ctx.md, idx[0], idx[-1]) * 100_000
    if ctx.md.extra is not None and "TQQQ" in ctx.md.extra.close:      # naive-leverage benchmark
        t = ctx.md.extra.close["TQQQ"].loc[idx[0]:idx[-1]]
        bm["TQQQ (3x buy&hold)"] = t / t.iloc[0] * 100_000
    rf = ctx.md.bonds.close["SHY"].pct_change().loc[idx[0]:idx[-1]]
    navs = pd.DataFrame({k: r["ledger"].nav for k, r in res.items()}).join(bm)
    for k in navs:
        p = perf(navs[k], rf)
        p.update(period_stats(navs[k], rf))
        if k in res:
            tr = res[k]["trades"]
            tr = tr[tr.side.isin(["BUY", "SELL"])] if len(tr) else tr
            yrs = len(navs) / 252
            p["turnover"] = (tr.shares.abs() * tr.price).sum() / res[k]["ledger"].nav.mean() / yrs if len(tr) else 0
            p["avg_exposure"] = res[k]["ledger"].equity_w.mean()
        rows[k] = p
    table = pd.DataFrame(rows).T
    yearly = navs.resample("YE").last().pct_change()
    yearly.iloc[0] = navs.resample("YE").last().iloc[0] / navs.iloc[0] - 1
    yearly.index = yearly.index.year
    table.to_csv(out / "summary.csv")
    yearly.T.to_csv(out / "yearly.csv")
    navs.to_csv(out / "navs.csv")
    if attrib:
        for k, r in res.items():
            summarize_attribution(attribution(r, ctx)).to_csv(out / f"attribution_{re.sub(r'[^A-Za-z0-9_.-]+', '_', k)}.csv")
    with open(out / "_raw.pkl", "wb") as f:
        pickle.dump(res, f)
    print(table[["cagr", "vol", "sharpe", "max_drawdown", "calmar"]].round(3).to_string())
    return table, yearly, res


def v3_candidates():
    """A-priori candidate set, each isolating one exposure-management idea (see DIAGNOSTICS.md)."""
    from ..strategies.voltarget import VolTargetParams, VolTargetStrategy
    from ..strategies.decile import DecileParams
    raw = DecileParams(use_regime=False, beta_cap=False)
    V = lambda name, **kw: (name, VolTargetStrategy(name.replace(" ", "_"), VolTargetParams(selection=raw, **kw)))
    full = dict(sigma_target=10.0, shock_cap=1.0)              # sigma huge -> E = lev_max always
    return [
        V("A fully invested 1.0x", lev_max=1.0, **full),
        V("B voltarget22 1.0x", lev_max=1.0, shock_cap=1.0),
        V("C voltarget22 <=1.5x", lev_max=1.5, shock_cap=1.0),
        V("D voltarget22 <=1.5x +shock filter", lev_max=1.5, shock_cap=0.30),
        V("E voltarget22 <=1.5x +trend filter", lev_max=1.5, shock_cap=1.0, trend_filter=True),
        V("F constant 1.3x", lev_max=1.3, **full),
        ("G = A on pre-2015 universe", VolTargetStrategy("G", VolTargetParams(
            selection=DecileParams(use_regime=False, beta_cap=False, universe="pre2015"), lev_max=1.0, **full))),
        ("H = E on pre-2015 universe", VolTargetStrategy("H", VolTargetParams(
            selection=DecileParams(use_regime=False, beta_cap=False, universe="pre2015"), lev_max=1.5,
            shock_cap=1.0, trend_filter=True))),
    ]


def final_candidates():
    from ..strategies.voltarget import VolTargetParams, VolTargetStrategy
    from ..strategies.decile import DecileParams
    sel = DecileParams(use_regime=False, beta_cap=False)
    pre = DecileParams(use_regime=False, beta_cap=False, universe="pre2015")
    P = lambda s, lev: VolTargetParams(selection=s, vol_target=False, lev_max=lev, shock_cap=1.0, trend_filter=True)
    return [
        ("I full 1.0x + trend filter", VolTargetStrategy("I", P(sel, 1.0))),
        ("J 1.3x + trend filter", VolTargetStrategy("J", P(sel, 1.3))),
        ("K = I on pre-2015 universe", VolTargetStrategy("K", P(pre, 1.0))),
        ("L = J on pre-2015 universe", VolTargetStrategy("L", P(pre, 1.3))),
    ]


def v5_candidates():
    from ..strategies.decile import DecileParams
    from ..strategies.leveraged import LeveragedThemeStrategy, LevParams
    from ..strategies.v5_sleeves import (LeadLagOUStrategy, MetaKellyStrategy, MetaParams,
                                         SqueezeBreakoutStrategy)
    from ..strategies.voltarget import VolTargetParams, VolTargetStrategy
    v3p = lambda feats="base": VolTargetParams(selection=DecileParams(use_regime=False, beta_cap=False, features=feats),
                                               vol_target=False, lev_max=1.0, shock_cap=1.0, trend_filter=True)
    sleeves = lambda: [("core", VolTargetStrategy("core", v3p())),
                       ("letf2x", LeveragedThemeStrategy("letf2x", LevParams(core_weight=0.0, sleeve_weight=1.0,
                                                                             leverage=2.0))),
                       ("s3", LeadLagOUStrategy()), ("s2", SqueezeBreakoutStrategy())]
    caps = (1.0, 0.3, 0.5, 0.5)
    return [
        ("v3_alpha_trend", registry.get("v3_alpha_trend")),
        ("v4_risk1_130", registry.get("v4_risk1_130")),
        ("S3 lead-lag OU (standalone)", LeadLagOUStrategy()),
        ("S2 squeeze breakout (standalone)", SqueezeBreakoutStrategy()),
        ("v3 + v5 features (S1 Levy, S3 lead-lag/reversal)", VolTargetStrategy("v3f", v3p("base+v5"))),
        ("M1 meta Kelly (no shift damping)", MetaKellyStrategy("M1", sleeves(), MetaParams(caps=caps, shift_damping=False))),
        ("M2 meta Kelly + shift damping (plan v5)", MetaKellyStrategy("M2", sleeves(), MetaParams(caps=caps))),
        ("M3 = M2 + drawdown breaker", MetaKellyStrategy("M3", sleeves(), MetaParams(caps=caps, dd_breaker=0.15))),
    ]


def deep_candidates():
    from ..strategies.decile import DecileParams
    from ..strategies.leveraged import LeveragedThemeStrategy, LevParams
    from ..strategies.v5_sleeves import LeadLagOUStrategy, MetaKellyStrategy, MetaParams, SqueezeBreakoutStrategy
    from ..strategies.voltarget import VolTargetParams, VolTargetStrategy
    sel = lambda kind: DecileParams(use_regime=False, beta_cap=False, model_kind=kind)
    v3 = lambda kind: VolTargetParams(selection=sel(kind), vol_target=False, lev_max=1.0, shock_cap=1.0, trend_filter=True)
    sleeves = lambda: [("core", VolTargetStrategy("core", v3("lgbm"))),
                       ("letf2x", LeveragedThemeStrategy("letf2x", LevParams(core_weight=0.0, sleeve_weight=1.0,
                                                                             leverage=2.0))),
                       ("s3", LeadLagOUStrategy()), ("s2", SqueezeBreakoutStrategy())]
    return [
        ("v3_alpha_trend", registry.get("v3_alpha_trend")),
        ("v4_risk1_130", registry.get("v4_risk1_130")),
        ("v4_risk2_220", registry.get("v4_risk2_220")),
        ("M4 meta half-Kelly + shift damping", MetaKellyStrategy("M4", sleeves(), MetaParams(
            kelly_fraction=0.5, caps=(1.0, 0.3, 0.5, 0.5)))),
        ("D1 v3 structure, deep+LGBM online ensemble", VolTargetStrategy("D1", v3("deep_ens"))),
        ("D2 v3 structure, deep only", VolTargetStrategy("D2", v3("deep"))),
        ("D3 risk1 structure (130%), deep ensemble", LeveragedThemeStrategy("D3", LevParams(
            selection=sel("deep_ens"), core_weight=0.7, sleeve_weight=0.3, leverage=2.0))),
        ("D4 risk2 structure (220%), deep ensemble", LeveragedThemeStrategy("D4", LevParams(
            selection=sel("deep_ens"), core_weight=0.4, sleeve_weight=0.6, leverage=3.0))),
    ]


def v6_candidates(kind="deep"):
    from ..strategies.decile import DecileParams
    from ..strategies.adaptive import AdaptiveParams, AdaptiveStrategy
    from ..strategies.voltarget import VolTargetParams, VolTargetStrategy
    base = lambda: VolTargetParams(selection=DecileParams(use_regime=False, beta_cap=False, model_kind=kind),
                                   vol_target=False, lev_max=1.0, shock_cap=0.30, trend_filter=False)
    ad = lambda **kw: AdaptiveParams(base=base(), **kw)
    v5 = VolTargetParams(selection=DecileParams(use_regime=False, beta_cap=False, model_kind=kind), vol_target=False,
                         lev_max=1.0, shock_cap=1.0, trend_filter=True)
    return [
        ("v5_deep_100 (reference)", VolTargetStrategy("ref", v5)),
        ("A0 flow tilt only (always 100%)", AdaptiveStrategy("A0", ad(side_exposure=1.0, bear_exposure=1.0,
                                                                     bull_risk=1.0, bear_risk=1.0, bull_theta=1.0))),
        ("A1 market states only (no flow)", AdaptiveStrategy("A1", ad(flow_k=0.0))),
        ("v6_adaptive_100", AdaptiveStrategy("v6_adaptive_100", ad(bull_gross=1.0))),
        ("v6_adaptive_lev150", AdaptiveStrategy("v6_adaptive_lev150", ad(bull_gross=1.5))),
    ]


def v7_candidates():
    from ..strategies import registry as R
    return [("v5_deep_100 (fee-blind)", R.get("v5_deep_100")),
            ("v6_adaptive_100 (fee-blind)", R.get("v6_adaptive_100")),
            ("v7_deep_fee", R.get("v7_deep_fee")),
            ("v7_adaptive_fee", R.get("v7_adaptive_fee")),
            ("v7_adaptive_fee_lev150", R.get("v7_adaptive_fee_lev150"))]


def v8_candidates():
    from ..strategies import registry as R
    return [(n, R.get(n)) for n in ("v8_mix_stocks_tqqq", "v8_mix_lev150_tqqq", "v8_deep_ens_220_fee",
                                    "v5_deep_ens_220")]


def grid_candidates(sel="raw"):
    from ..strategies.voltarget import VolTargetParams, VolTargetStrategy
    from ..strategies.decile import DecileParams
    base = DecileParams(use_regime=False, beta_cap=False) if sel == "raw" else DecileParams(
        target="ipca_residual", covariance="gerber_rmt", calibrator="conformal_pid", use_regime=False, beta_cap=False)
    c = []
    for st in (0.18, 0.22, 0.26):
        for lev in (1.0, 1.25, 1.5):
            p = VolTargetParams(selection=base, sigma_target=st, lev_max=lev)
            c.append((f"s{int(st*100)} L{lev}", VolTargetStrategy(f"grid_{st}_{lev}", p)))
    return c


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="v3", choices=["v3", "final", "risk", "v5", "deep", "v6", "v6_lgbm", "v7", "v8", "grid_raw", "grid_ipca", "registry"])
    ap.add_argument("--names", default="")
    ap.add_argument("--out", default=None)
    ap.add_argument("--commission", type=float, default=0.0, help="broker commission per trade, e.g. 0.0025")
    a = ap.parse_args()
    if a.set == "v3":
        cands = v3_candidates()
    elif a.set == "final":
        cands = final_candidates()
    elif a.set == "v8":
        cands = v8_candidates()
    elif a.set == "v7":
        cands = v7_candidates()
    elif a.set.startswith("v6"):
        cands = v6_candidates("lgbm" if a.set == "v6_lgbm" else "deep")
    elif a.set == "deep":
        cands = deep_candidates()
    elif a.set == "v5":
        cands = v5_candidates()
    elif a.set == "risk":
        cands = [(n, registry.get(n)) for n in ("v3_alpha_trend", "v3_alpha_trend_lev130", "v4_risk1_130",
                                                 "v4_risk2_220", "v4_risk3_300")]
    elif a.set.startswith("grid"):
        cands = grid_candidates(a.set.split("_")[1])
    else:
        cands = [(n, registry.get(n)) for n in a.names.split(",")]
    evaluate(cands, out=a.out, attrib=a.set != "grid_raw" and a.set != "grid_ipca", commission=a.commission)
