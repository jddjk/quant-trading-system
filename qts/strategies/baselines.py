"""Model-free baselines. They answer "does the ML model / the regime engine add value?"."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..config import CFG
from .base import Strategy


@dataclass(frozen=True)
class RegimeFundParams:
    fund: str = "QQQ"


class RegimeFundStrategy(Strategy):
    """Equity sleeve = one index ETF; regime engine sets equity/bond/cash. Isolates the regime value."""

    def __init__(self, name: str, params: RegimeFundParams = RegimeFundParams(), description: str = ""):
        super().__init__(name, params, description)

    def decide(self, date, nav, investable, w_now, reason):
        band = self.band(date)
        targets = {self.params.fund: band.equity}
        for b, w in self.bond_sleeve(date, band.bond).items():
            targets[b] = targets.get(b, 0.0) + w
        return dict(date=str(date.date()), regime=self.regime_row(date).regime, reason=reason, targets=targets)


@dataclass(frozen=True)
class MomentumParams:
    n_names: int = 20
    use_regime: bool = True


class MomentumStrategy(Strategy):
    """Classic 12-1 month momentum, top-N equal weight. Isolates the value of the ML model."""

    def __init__(self, name: str, params: MomentumParams = MomentumParams(), description: str = ""):
        super().__init__(name, params, description)

    def prepare(self, ctx):
        c = ctx.md.stocks.close
        self.mom = c.shift(21) / c.shift(252) - 1

    def decide(self, date, nav, investable, w_now, reason):
        regime = self.regime_row(date).regime if self.params.use_regime else "bull"
        band = CFG.regime_bands[regime]
        m = self.mom.loc[date].dropna()
        try:
            elig = self.ctx.X.loc[date].index
            m = m.reindex(elig).dropna()
        except KeyError:
            pass
        top = m.sort_values(ascending=False).index[: self.params.n_names]
        targets = {t: band.equity / len(top) for t in top} if len(top) else {}
        for b, w in self.bond_sleeve(date, band.bond).items():
            targets[b] = targets.get(b, 0.0) + w
        return dict(date=str(date.date()), regime=regime, reason=reason, targets=targets)
