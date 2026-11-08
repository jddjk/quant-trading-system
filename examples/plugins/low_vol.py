"""Example plug-in strategy: lowest-volatility stocks inside the regime bands.
Copy this file to plugins/ (next to paper/) to register it."""
from dataclasses import dataclass

from qts.strategies.base import Strategy
from qts.strategies.registry import register


@dataclass(frozen=True)
class LowVolParams:
    n: int = 25
    lookback: int = 60


class LowVolStrategy(Strategy):
    def prepare(self, ctx):
        self.vol = ctx.md.stocks.close.pct_change(fill_method=None).rolling(self.params.lookback).std()

    def decide(self, date, nav, investable, w_now, reason):
        band = self.band(date)
        pick = self.vol.loc[date].dropna().nsmallest(self.params.n).index
        targets = {t: band.equity / len(pick) for t in pick} if len(pick) else {}
        targets.update(self.bond_sleeve(date, band.bond))
        return {"targets": targets, "reason": reason, "date": str(date.date())}


register(lambda: LowVolStrategy("example_low_vol_25", LowVolParams(), "Example: 25 lowest-vol stocks"),
         "example_low_vol_25")
