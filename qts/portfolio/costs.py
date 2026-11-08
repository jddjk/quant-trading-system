"""Transaction cost model: commission + half spread + square-root impact."""
from __future__ import annotations

import numpy as np

from ..config import CFG


def half_spread(adv_dollar: float, is_bond: bool = False) -> float:
    if is_bond:
        return 1e-4
    return (CFG.half_spread_bps if adv_dollar >= 50e6 else CFG.half_spread_bps_small) * 1e-4


def trade_cost(dollars: float, adv_dollar: float, sigma_daily: float, is_bond: bool = False) -> float:
    d = abs(dollars)
    if d == 0:
        return 0.0
    adv = max(adv_dollar, 1e6) if np.isfinite(adv_dollar) else 1e7
    sd = sigma_daily if np.isfinite(sigma_daily) else 0.02
    rate = CFG.commission_bps * 1e-4 + half_spread(adv, is_bond) + CFG.impact_eta * sd * np.sqrt(d / adv)
    return d * rate


def linear_cost_rate(nav: float, adv_dollar: np.ndarray, sigma_daily: np.ndarray) -> np.ndarray:
    """Per-unit-weight cost used inside the optimizer (evaluated at a 2% NAV trade)."""
    adv = np.where(np.isfinite(adv_dollar), np.maximum(adv_dollar, 1e6), 1e7)
    sd = np.where(np.isfinite(sigma_daily), sigma_daily, 0.02)
    hs = np.where(adv >= 50e6, CFG.half_spread_bps, CFG.half_spread_bps_small) * 1e-4
    return CFG.commission_bps * 1e-4 + hs + CFG.impact_eta * sd * np.sqrt(0.02 * nav / adv)
