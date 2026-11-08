"""Interval calibrators (pluggable): ACI (v1) and Conformal PID (v4 plan sec. 3).

Both observe the miss-rate of the model's 80% predictive interval on realised
labels and output a risk multiplier in [1, 2] consumed by the optimizer.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np

from ..config import CFG
from .aci import ACIState
from .decile import predictive_quantile


@dataclass
class ConformalPID:
    """Delta_q = Kp*err + Ki*sat(sum rho^k err) + Kd*(err - err_prev); err = miss - target.
    `offset` widens the interval in z-units (vol-scaled return)."""
    target: float = CFG.aci_target
    kp: float = 0.5
    ki: float = 0.3
    kd: float = 0.2
    rho: float = 0.95
    c_sat: float = 1.0
    offset: float = 0.0
    integ: float = 0.0
    prev_err: float = 0.0
    n: int = 0
    misses: int = 0

    @property
    def alpha(self) -> float:          # interface parity with ACI (interval level used for scoring)
        return self.target

    def miss_rate(self, P, edges, z) -> float:
        lo = predictive_quantile(P, edges, self.target / 2) - self.offset
        hi = predictive_quantile(P, edges, 1 - self.target / 2) + self.offset
        return float(np.mean((z < lo) | (z > hi)))

    def update(self, miss_rate: float, n_obs: int = 1):
        err = miss_rate - self.target
        self.integ = self.rho * self.integ + err
        sat = self.c_sat * math.tan(max(-1.5, min(1.5, self.integ / self.c_sat)))
        delta = self.kp * err + self.ki * sat + self.kd * (err - self.prev_err)
        self.offset = float(np.clip(self.offset + delta, 0.0, 2.0))
        self.prev_err = err
        self.n += n_obs
        self.misses += int(round(miss_rate * n_obs))

    @property
    def coverage(self) -> float:
        return 1 - self.misses / self.n if self.n else float("nan")

    def risk_multiplier(self) -> float:
        return float(np.clip(1.0 + self.offset, 1.0, 2.0))

    def to_dict(self):
        return asdict(self)


class ACICalibrator(ACIState):
    def miss_rate(self, P, edges, z) -> float:
        lo = predictive_quantile(P, edges, self.alpha / 2)
        hi = predictive_quantile(P, edges, 1 - self.alpha / 2)
        return float(np.mean((z < lo) | (z > hi)))


CALIBRATORS = {"aci": ACICalibrator, "conformal_pid": ConformalPID}
