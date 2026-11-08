"""Adaptive Conformal Inference (Gibbs & Candes 2021) for interval coverage.

alpha_{t+1} = alpha_t + eta * (alpha_target - miss_t)
A miss shrinks alpha -> wider intervals; we turn the implied widening into a
risk multiplier used by the optimizer (more misses => larger tail penalty,
lower gross exposure).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np

from ..config import CFG
from .decile import predictive_quantile


@dataclass
class ACIState:
    alpha: float = CFG.aci_target
    n: int = 0
    misses: int = 0

    def update(self, miss_rate: float, n_obs: int = 1):
        self.alpha = float(np.clip(self.alpha + CFG.aci_eta * n_obs ** 0.5 * (CFG.aci_target - miss_rate),
                                   0.02, 0.5))
        self.n += n_obs
        self.misses += int(round(miss_rate * n_obs))

    @property
    def coverage(self) -> float:
        return 1 - self.misses / self.n if self.n else float("nan")

    def risk_multiplier(self) -> float:
        """1.0 when calibrated; up to 2.0 when the model keeps missing."""
        return float(np.clip(CFG.aci_target / self.alpha, 1.0, 2.0))

    def to_dict(self):
        return asdict(self)


def interval_miss_rate(p: np.ndarray, edges: np.ndarray, z_real: np.ndarray, alpha: float) -> float:
    lo = predictive_quantile(p, edges, alpha / 2)
    hi = predictive_quantile(p, edges, 1 - alpha / 2)
    return float(np.mean((z_real < lo) | (z_real > hi)))
