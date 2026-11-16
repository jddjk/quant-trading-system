"""Fixed-weight mix of strategies in one account (e.g. the stock model + the leveraged-index trend strategy).

Each sleeve runs as its own shadow book; the account holds weight_k x sleeve_k's targets. Sleeves that lose
money at different times make the mix smoother than either alone (reports/STRATEGY_MENU.md).
"""
from __future__ import annotations

from dataclasses import dataclass

from .v5_sleeves import MetaKellyStrategy


@dataclass(frozen=True)
class MixParams:
    weights: tuple = (0.5, 0.5)
    cash_vehicle: str = "SHY"
    lookback: int = 252          # bookkeeping only (sleeve return history)


class FixedMixStrategy(MetaKellyStrategy):
    def __init__(self, name, sleeves, params: MixParams = MixParams(), description: str = ""):
        super().__init__(name, sleeves, params, description)

    def allocate(self, date) -> dict:
        return {k: float(w) for (k, _), w in zip(self.sleeves, self.mp.weights)}

    def decide(self, date, nav, investable, w_now, reason):
        info = super().decide(date, nav, investable, w_now, reason)
        info.pop("d_shift", None)
        return info
