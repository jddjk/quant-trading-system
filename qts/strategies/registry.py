"""Strategy registry.

Three ways to add a strategy WITHOUT touching existing ones:

1. Built-in catalog below (code review + tests).
2. A JSON file in `strategies/` (no code), e.g. strategies/v2b_no_dro.json:
       {"name": "v2b_no_dro", "base": "decile",
        "description": "v2 without DRO",
        "params": {"target": "ipca_residual", "covariance": "gerber_rmt", "wdro_eps": 0}}
   Supported bases: "decile", "momentum", "regime_fund".
3. A Python plug-in in `plugins/*.py` that defines a Strategy subclass and calls
   `register(MyStrategy("my_name", ...))`. Works with the packaged executable too.

Names are permanent. Paper accounts are keyed by name and pinned to the
strategy fingerprint, so changing a strategy means giving it a new name.
"""
from __future__ import annotations

import importlib.util
import json
from dataclasses import fields
from pathlib import Path
from typing import Callable

from ..config import ROOT
from .base import Strategy
from .baselines import MomentumParams, MomentumStrategy, RegimeFundParams, RegimeFundStrategy
from .decile import DecileParams, DecileStrategy
from .leveraged import LeveragedThemeStrategy, LevParams
from .voltarget import VolTargetParams, VolTargetStrategy

_FACTORIES: dict[str, Callable[[], Strategy]] = {}

BASES = {
    "decile": (DecileStrategy, DecileParams),
    "momentum": (MomentumStrategy, MomentumParams),
    "regime_fund": (RegimeFundStrategy, RegimeFundParams),
}


def register(factory_or_strategy, name: str | None = None, created_api: int | None = None):
    """Register a zero-arg factory (preferred) or a Strategy instance. `created_api` pins the parameter-schema
    generation the strategy was created under (built-ins only; new strategies use the current level)."""
    if created_api is not None:
        inner = factory_or_strategy

        def factory_or_strategy():
            s = inner()
            s.created_api = created_api
            return s
    if isinstance(factory_or_strategy, Strategy):
        s = factory_or_strategy
        cls, params, desc = type(s), s.params, s.description
        nm = name or s.name
        _FACTORIES[nm] = lambda: cls(nm, params, desc)
    else:
        nm = name or factory_or_strategy().name
        _FACTORIES[nm] = factory_or_strategy


# ------------------------------------------------------------------ built-in catalog
register(lambda: DecileStrategy(
    "v1_decile_lgbm", DecileParams(),
    "Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands."),
    "v1_decile_lgbm", created_api=1)
register(lambda: DecileStrategy(
    "v2_residual_robust",
    DecileParams(target="ipca_residual", covariance="gerber_rmt", calibrator="conformal_pid", wdro_eps=0.02),
    "v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, "
    "Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration."),
    "v2_residual_robust", created_api=1)
register(lambda: MomentumStrategy(
    "base_momentum_12_1", MomentumParams(),
    "Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML)."),
    "base_momentum_12_1", created_api=1)
register(lambda: RegimeFundStrategy(
    "base_regime_qqq", RegimeFundParams("QQQ"),
    "Baseline: QQQ for the equity sleeve, same regime bands (regime engine only)."),
    "base_regime_qqq", created_api=1)


_V3_SEL = DecileParams(use_regime=False, beta_cap=False)
register(lambda: VolTargetStrategy(
    "v3_alpha_trend",
    VolTargetParams(selection=_V3_SEL, vol_target=False, lev_max=1.0, shock_cap=1.0, trend_filter=True),
    "v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved "
    "into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md."),
    "v3_alpha_trend", created_api=2)
register(lambda: VolTargetStrategy(
    "v3_alpha_trend_lev130",
    VolTargetParams(selection=_V3_SEL, vol_target=False, lev_max=1.3, shock_cap=1.0, trend_filter=True),
    "v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter "
    "is on. Higher return target, deeper drawdowns."),
    "v3_alpha_trend_lev130", created_api=2)


# High-risk tiers: ML core + theme-diversified leveraged-ETF sleeve (qts/strategies/leveraged.py)
register(lambda: LeveragedThemeStrategy(
    "v4_risk1_130", LevParams(core_weight=0.7, sleeve_weight=0.3, leverage=2.0),
    "RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). "
    "Max gross exposure ~130% without a margin account."), "v4_risk1_130", created_api=2)
register(lambda: LeveragedThemeStrategy(
    "v4_risk2_220", LevParams(core_weight=0.4, sleeve_weight=0.6, leverage=3.0),
    "RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%."),
    "v4_risk2_220", created_api=2)
register(lambda: LeveragedThemeStrategy(
    "v4_risk3_300", LevParams(core_weight=0.0, sleeve_weight=1.0, leverage=3.0),
    "RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. "
    "Max gross exposure ~300%. Can lose most of its value quickly."), "v4_risk3_300", created_api=2)


# ---- v5 round (created at schema level 3): distribution shift + deep learning (reports/V5_AND_DEEP.md)
def _v5_meta():
    from .v5_sleeves import LeadLagOUStrategy, MetaKellyStrategy, MetaParams, SqueezeBreakoutStrategy
    v3p = VolTargetParams(selection=DecileParams(use_regime=False, beta_cap=False), vol_target=False,
                          lev_max=1.0, shock_cap=1.0, trend_filter=True)
    sleeves = [("core", VolTargetStrategy("core", v3p)),
               ("letf2x", LeveragedThemeStrategy("letf2x", LevParams(core_weight=0.0, sleeve_weight=1.0, leverage=2.0))),
               ("s3", LeadLagOUStrategy()), ("s2", SqueezeBreakoutStrategy())]
    for _, sl in sleeves:
        sl.created_api = 3                      # parameter schema of the day it was created (fingerprint stability)
    return MetaKellyStrategy(
        "v5_meta_kelly_shift", sleeves, MetaParams(caps=(1.0, 0.3, 0.5, 0.5)),
        "Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves "
        "(v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. "
        "Goal: higher Sharpe and shallower drawdowns, not maximum return.")


register(_v5_meta, "v5_meta_kelly_shift", created_api=3)
_DSEL = lambda kind: DecileParams(use_regime=False, beta_cap=False, model_kind=kind)
_DV3 = lambda kind: VolTargetParams(selection=_DSEL(kind), vol_target=False, lev_max=1.0, shock_cap=1.0,
                                    trend_filter=True)
register(lambda: VolTargetStrategy(
    "v5_deep_ens_100", _DV3("deep_ens"),
    "Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental "
    "fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance."),
    "v5_deep_ens_100", created_api=3)
register(lambda: VolTargetStrategy(
    "v5_deep_100", _DV3("deep"),
    "Deep model only (no LightGBM blend); fully invested + 200-day trend insurance."), "v5_deep_100", created_api=3)
register(lambda: LeveragedThemeStrategy(
    "v5_deep_ens_130", LevParams(selection=_DSEL("deep_ens"), core_weight=0.7, sleeve_weight=0.3, leverage=2.0),
    "Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure)."), "v5_deep_ens_130", created_api=3)
register(lambda: LeveragedThemeStrategy(
    "v5_deep_ens_220", LevParams(selection=_DSEL("deep_ens"), core_weight=0.4, sleeve_weight=0.6, leverage=3.0),
    "HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns."),
    "v5_deep_ens_220", created_api=3)



def _v6(name, desc, **kw):
    from .adaptive import AdaptiveParams, AdaptiveStrategy
    return lambda: AdaptiveStrategy(name, AdaptiveParams(**kw), desc)


register(_v6("v6_adaptive_100",
             "Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); "
             "sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).",
             bull_gross=1.0), "v6_adaptive_100", created_api=3)
register(_v6("v6_adaptive_lev150",
             "As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. "
             "Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).",
             bull_gross=1.5), "v6_adaptive_lev150", created_api=3)


def _v7(name, desc, bull_gross=1.0, structure="adaptive"):
    from .adaptive import AdaptiveParams, AdaptiveStrategy
    sel = DecileParams(use_regime=False, beta_cap=False, model_kind="deep", fee_bps=25.0)
    if structure == "deep":
        return lambda: VolTargetStrategy(name, VolTargetParams(selection=sel, vol_target=False, lev_max=1.0,
                                                               shock_cap=1.0, trend_filter=True), desc)
    base = VolTargetParams(selection=sel, vol_target=False, lev_max=1.0, shock_cap=0.30, trend_filter=False)
    return lambda: AdaptiveStrategy(name, AdaptiveParams(base=base, bull_gross=bull_gross, flow_k=0.0), desc)


register(_v7("v7_deep_fee", "v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).",
             structure="deep"), "v7_deep_fee")
register(_v7("v7_adaptive_fee",
             "Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the "
             "optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests)."),
         "v7_adaptive_fee")
register(_v7("v7_adaptive_fee_lev150", "v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).",
             bull_gross=1.5), "v7_adaptive_fee_lev150")


def _macro(name, desc, **kw):
    from .macro_letf import MacroTrendLETF, MacroTrendParams
    return lambda: MacroTrendLETF(name, MacroTrendParams(**kw), desc)


register(_macro("macro_trend_tqqq",
                "Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% "
                "volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as "
                "defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index."),
         "macro_trend_tqqq")
register(_macro("macro_trend_tqqq_aggr",
                "Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). "
                "Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.",
                target_vol=0.70), "macro_trend_tqqq_aggr")


def _macro_vix():
    from .macro_letf import MacroTrendVixLETF, MacroTrendVixParams
    return MacroTrendVixLETF("macro_trend_tqqq_vix", MacroTrendVixParams(),
                             "Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose "
                             "history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from "
                             "this account's start date. Needs --policy kr_retail_leveraged_index.")


register(_macro_vix, "macro_trend_tqqq_vix")


def _mix(name, desc, parts, weights):
    def f():
        from .mix import FixedMixStrategy, MixParams
        return FixedMixStrategy(name, [(k, get(k)) for k in parts], MixParams(weights=tuple(weights)), desc)
    return f


register(_mix("v8_mix_stocks_tqqq",
              "50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. "
              "Needs --policy kr_retail_leveraged_index.", ["v7_adaptive_fee", "macro_trend_tqqq"], [0.5, 0.5]),
         "v8_mix_stocks_tqqq")
register(_mix("v8_mix_lev150_tqqq",
              "50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). "
              "Needs --policy kr_retail_leveraged_index.", ["v7_adaptive_fee_lev150", "macro_trend_tqqq"], [0.5, 0.5]),
         "v8_mix_lev150_tqqq")
register(lambda: LeveragedThemeStrategy(
    "v8_deep_ens_220_fee", LevParams(selection=DecileParams(use_regime=False, beta_cap=False, model_kind="deep_ens",
                                                            fee_bps=25.0),
                                     core_weight=0.4, sleeve_weight=0.6, leverage=3.0),
    "v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%)."),
    "v8_deep_ens_220_fee")

# ------------------------------------------------------------------ user extensions
def _build_from_spec(spec: dict) -> Callable[[], Strategy]:
    cls, pcls = BASES[spec["base"]]
    allowed = {f.name for f in fields(pcls)}
    bad = set(spec.get("params", {})) - allowed
    if bad:
        raise ValueError(f"{spec['name']}: unknown params {sorted(bad)}; allowed: {sorted(allowed)}")
    params = pcls(**spec.get("params", {}))
    return lambda: cls(spec["name"], params, spec.get("description", ""))


def load_user_strategies(root: Path = ROOT):
    for f in sorted((root / "strategies").glob("*.json")) if (root / "strategies").exists() else []:
        spec = json.loads(f.read_text())
        if spec["name"] in _FACTORIES:
            raise ValueError(f"{f}: strategy name '{spec['name']}' already exists; names are permanent")
        _FACTORIES[spec["name"]] = _build_from_spec(spec)
    for f in sorted((root / "plugins").glob("*.py")) if (root / "plugins").exists() else []:
        mod_spec = importlib.util.spec_from_file_location(f"qts_plugin_{f.stem}", f)
        mod = importlib.util.module_from_spec(mod_spec)
        mod_spec.loader.exec_module(mod)   # plug-in calls register(...)


_loaded = False


def get(name: str) -> Strategy:
    _ensure()
    if name not in _FACTORIES:
        raise KeyError(f"unknown strategy '{name}'. Available: {', '.join(names())}")
    return _FACTORIES[name]()


def names() -> list[str]:
    _ensure()
    return list(_FACTORIES)


def _ensure():
    global _loaded
    if not _loaded:
        _loaded = True
        load_user_strategies()
