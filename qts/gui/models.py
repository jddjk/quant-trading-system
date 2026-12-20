"""Model / strategy descriptions for the dashboard's Models tab (no Streamlit here, so it can be tested).

One row per registered strategy: family, plain description, how it trades, risk (leverage, fee-aware, needed
account policy), the backtest numbers from the published reports, and the paper record so far.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..config import PAPER_DIR

REPO = Path(__file__).resolve().parents[2]

# prefix -> (family, what the family is, report)
FAMILIES = [
    ("base_", "Baselines", "Simple rules (12-1 momentum, QQQ + regime engine) kept to check that the machine "
     "learning adds anything.", "reports/COMPARE.md"),
    ("v1_", "v1 (MVP)", "LightGBM forecasts which decile each of ~100 stocks lands in over 20 trading days; a "
     "convex optimizer turns that into weights inside regime bands (bull / transition / shock).",
     "reports/COMPARE.md"),
    ("v2_", "v2 (robust)", "v1 plus academic robustness upgrades: residual target, Gerber covariance, "
     "Wasserstein-DRO, conformal calibration.", "docs/PLAN_V4_REVIEW.md"),
    ("v3_", "v3 (trend insurance)", "v1's stock selection, fully invested; exposure halved into short T-bills only "
     "while SPY and QQQ are both below their 200-day averages.", "reports/DIAGNOSTICS.md"),
    ("v4_", "v4 (risk tiers)", "ML stock book plus a trend-filtered sleeve of 2x / 3x theme ETFs: 130%, 220% or "
     "300% gross exposure.", "reports/RISK_TIERS.md"),
    ("v5_", "v5 (deep learning)", "Transformer stock model (RevIN, temporal attention, market-gated FiLM, "
     "cross-stock attention), alone or blended with LightGBM; optional 2x/3x ETF sleeves.",
     "reports/V5_AND_DEEP.md"),
    ("v6_", "v6 (market-adaptive)", "Deep model with exposure set by the market state (bull 100% / sideways 90% "
     "/ bear 45%), sector money-flow and news tilts.", "reports/V6_ADAPTIVE.md"),
    ("v7_", "v7 (fee-aware)", "v5/v6 with Toss's 0.25% commission inside the optimizer, so it trades about half "
     "as often.", "reports/V6_ADAPTIVE.md"),
    ("v8_", "v8 (mixes)", "Fee-aware stock model and leveraged-index trend in one account, or the 220% ETF tier "
     "with fees.", "reports/STRATEGY_MENU.md"),
    ("macro_", "Macro leveraged ETFs", "No single stocks: TQQQ while the Nasdaq-100 trend is up, sized by "
     "volatility and the macro regime, bonds / gold ETFs as defence.", "reports/MACRO_LETF.md"),
]
MIX_ALIASES = {"50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq": "v8_mix_lev150_tqqq",
               "50% v7_adaptive_fee + 50% macro_trend_tqqq": "v8_mix_stocks_tqqq"}


def family(name: str) -> tuple[str, str, str]:
    for pre, fam, what, rep in FAMILIES:
        if name.startswith(pre):
            return fam, what, rep
    return "Other", "", ""


def _uses_leverage(name: str, strat) -> bool:
    from dataclasses import asdict
    try:
        p = strat.params
        d = asdict(p) if p is not None and hasattr(p, "__dataclass_fields__") else {}
    except Exception:
        d = {}
    return (d.get("bull_gross", 1.0) > 1.0 or d.get("sleeve_weight", 0) > 0 or d.get("lev_max", 1.0) > 1.0
            or "meta_kelly" in name or name.startswith(("macro_", "v8_mix")) or
            any(k in name for k in ("lev", "_130", "_220", "_300")))


def backtests() -> pd.DataFrame:
    """Published backtest numbers per registered name (after-fee table first, then the summary table)."""
    rows = {}
    s = REPO / "reports" / "summary_table.csv"
    if s.exists():
        t = pd.read_csv(s).dropna(subset=["Registered as"])
        for _, r in t.iterrows():
            rows[r["Registered as"]] = dict(bt_cagr=r["CAGR"], bt_sharpe=r["Sharpe"], bt_mdd=r["Max DD"],
                                            bt_source="reports/SUMMARY.md (before Toss fees)")
    a = REPO / "reports" / "all_strategies_after_fees.csv"
    if a.exists():
        t = pd.read_csv(a, index_col=0)
        for n, r in t.iterrows():
            n = MIX_ALIASES.get(n, n)
            rows[n] = dict(bt_cagr=r["cagr"], bt_sharpe=r["sharpe"], bt_mdd=r["mdd"],
                           bt_source="reports/STRATEGY_MENU.md (after 0.25% fees)")
    return pd.DataFrame.from_dict(rows, orient="index")


def best_strategy(candidates: list[str], fallback: str = "v7_adaptive_fee") -> str:
    """The candidate with the best backtest Sharpe AFTER the 0.25% Toss commission (reports/STRATEGY_MENU.md)."""
    a = REPO / "reports" / "all_strategies_after_fees.csv"
    if a.exists():
        t = pd.read_csv(a, index_col=0)
        t.index = [MIX_ALIASES.get(n, n) for n in t.index]
        t = t[t.index.isin(candidates)].sort_values("sharpe", ascending=False)
        if len(t):
            return str(t.index[0])
    return fallback if fallback in candidates else (candidates[0] if candidates else fallback)


def paper_record(name: str, paper_dirs: list[Path] | None = None) -> dict:
    for d in paper_dirs or [PAPER_DIR, REPO / "paper"]:
        p = d / name / "ledger.csv"
        if p.exists():
            led = pd.read_csv(p)
            if len(led):
                return dict(paper_since=str(led["date"].iloc[0])[:10], paper_days=len(led),
                            paper_return=float(led["nav"].iloc[-1]) / 100_000 - 1)
    return {}


def catalog() -> pd.DataFrame:
    from ..strategies import registry as R
    bt = backtests()
    rows = []
    for n in R.names():
        try:
            s = R.get(n)
            desc = s.description
        except Exception as e:
            s, desc = None, f"(could not load: {e})"
        fam, what, rep = family(n)
        lev = _uses_leverage(n, s) if s is not None else False
        r = dict(strategy=n, family=fam, description=desc, family_idea=what, report=rep, leveraged=lev,
                 fee_aware="fee" in n or n.startswith(("v8_mix", "macro_")),
                 policy="kr_retail_leveraged_index" if lev else "kr_retail_basic")
        if n in bt.index:
            r.update(bt.loc[n].to_dict())
        r.update(paper_record(n))
        rows.append(r)
    return pd.DataFrame(rows)
