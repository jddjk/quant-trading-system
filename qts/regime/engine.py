"""Regime engine: Bull / Transition / Shock with hysteresis.

All inputs are free and back-testable (VIX, VIX3M, SPY, HYG/IEF, 10y yield).
Risk level can rise immediately but falls only after CFG.regime_calm_days
consecutive calmer days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import CFG, REGIMES
from ..data.store import MarketData
from .bocpd import bocpd_short_run_prob
from .shift import mahalanobis_shift, sliced_w1

CHI2_99_DOF6 = 16.81


def regime_signals(md: MarketData) -> pd.DataFrame:
    cx = md.context.close
    spy = cx["SPY"]
    lr = np.log(spy).diff()
    s = pd.DataFrame(index=cx.index)
    s["vix"] = cx["^VIX"].ffill()
    s["term"] = (cx["^VIX"] / cx["^VIX3M"]).ffill()
    s["spy_200"] = spy / spy.rolling(200).mean() - 1
    s["spy_dd63"] = spy / spy.rolling(63).max() - 1
    s["spy_ret21"] = spy / spy.shift(21) - 1
    s["rvol20"] = lr.rolling(20).std() * np.sqrt(252)
    s["credit21"] = (cx["HYG"] / cx["IEF"]).pct_change(21)
    if "DGS10" in md.macro:
        y10 = md.macro["DGS10"].ffill()
        s["y10_chg63"] = y10 - y10.shift(63)
    else:
        s["y10_chg63"] = 0.0
    s["tlt_trend"] = (md.bonds.close["TLT"] / md.bonds.close["TLT"].rolling(100).mean() - 1)
    s["cp_prob"] = bocpd_short_run_prob(lr.fillna(0).values)
    F = pd.DataFrame({"r5": spy.pct_change(5), "lv": np.log(s["rvol20"]), "vix": s["vix"],
                      "term": s["term"], "cr": s["credit21"], "dd": s["spy_dd63"]})
    s["maha"] = mahalanobis_shift(F)
    s["sw1"] = sliced_w1(F)
    return s


def raw_level(r: pd.Series) -> tuple[int, list[str]]:
    """Map one day of signals to a risk level and the list of triggers that fired."""
    why = []
    if (r.vix > 32 and r.term > 1.0) or (r.spy_dd63 < -0.15 and r.rvol20 > 0.35):
        why.append("shock: VIX backwardation spike / crash drawdown")
        return 2, why
    checks = {
        "SPY below 200d MA": r.spy_200 < -0.01,
        "VIX > 25": r.vix > 25,
        "VIX term inversion": r.term > 1.0,
        "credit stress (HYG/IEF 21d < -3%)": r.credit21 < -0.03,
        "distribution shift (Mahalanobis 99%)": (r.maha > CHI2_99_DOF6) and (r.spy_ret21 < 0),
        "BOCPD changepoint + falling market": (r.cp_prob > 0.5) and (r.spy_ret21 < -0.03),
    }
    why = [k for k, v in checks.items() if bool(v)]
    # require two independent confirmations, or a broken long-term trend
    lvl = 1 if (len(why) >= 2 or checks["SPY below 200d MA"]) else 0
    return lvl, why


def classify(sig: pd.DataFrame) -> pd.DataFrame:
    levels, reasons, cur, calm = [], [], 0, 0
    for _, r in sig.iterrows():
        if r[["vix", "term", "spy_200"]].isna().any():
            lv, why = 0, ["warm-up"]
        else:
            lv, why = raw_level(r)
        if lv >= cur:
            cur, calm = lv, 0
        else:
            calm += 1
            if calm >= CFG.regime_calm_days:
                cur, calm = cur - 1, 0
        levels.append(cur)
        reasons.append("; ".join(why))
    out = sig.copy()
    out["level"] = levels
    out["regime"] = [REGIMES[i] for i in levels]
    out["why"] = reasons
    # soft probabilities for the dashboard (logistic on stress count)
    stress = (out["vix"] - 20) / 6 + 4 * (out["term"] - 0.92) / 0.08 * 0.25 - 10 * out["spy_200"].clip(upper=0.1)
    p_shock = 1 / (1 + np.exp(-(stress - 3)))
    p_trans = 1 / (1 + np.exp(-(stress - 0.5))) * (1 - p_shock)
    out["p_shock"], out["p_transition"] = p_shock, p_trans
    out["p_bull"] = 1 - p_shock - p_trans
    return out


def bond_choice(r: pd.Series) -> dict[str, float]:
    """Bond sleeve split. Rate shock (10y +75bp in 3m or TLT downtrend) -> short duration."""
    rate_shock = (r.get("y10_chg63", 0) > 0.75) or (r.get("tlt_trend", 0) < -0.03)
    if r["regime"] == "shock":
        return {"SHY": 1.0}
    if rate_shock:
        return {"SHY": 0.8, "IEF": 0.2}
    return {"IEF": 0.4, "TLT": 0.3, "LQD": 0.1, "SHY": 0.2}
