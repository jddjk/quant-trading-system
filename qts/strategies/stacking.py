"""Adaptive signal-stacking strategy (research: reports/stacking/STACKING.md).

At each decision the strategy re-learns how much to trust each of ~38 cross-sectional signals from their
realised rank IC on matured labels only (qts/research/stacking.py), optionally measured only in past periods
of the current market state (bull / transition / shock), and tilts a diversified long-only book toward the
composite score. It trades only every `every` trading days (fees: Toss 0.25%), holding its book in between.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .base import Strategy


@dataclass(frozen=True)
class StackParams:
    stacker: str = "ic_regime"     # ic | ic_regime | ridge | hedge | equal:<signals>
    H: int = 60                    # label horizon the signal weights are learned on
    every: int = 60                # trading days between rebalances
    weighting: str = "tilt"        # tilt | equal | invvol
    tilt: float = 1.0
    k: int = 15                    # holdings for equal / invvol
    window: int = 756


class StackingStrategy(Strategy):
    def __init__(self, name: str, params: StackParams = StackParams(), description: str = ""):
        super().__init__(name, params, description)
        self.last_pos: int | None = None
        self.held: list[str] = []

    def prepare(self, ctx):
        from ..research.panel import panel_from_context
        from ..research.stacking import Spec, learners
        p = self.params
        self.P = panel_from_context(ctx)
        self.signals = sorted(self.P.sig)
        self.spec = Spec(self.name, stacker=p.stacker, H=p.H, every=p.every, weighting=p.weighting, tilt=p.tilt,
                         k=p.k, window=p.window)
        self.book, self.ridge = learners(self.spec, self.P, self.signals, {}, {})
        self.daily = self.P.open_.pct_change(fill_method=None)

    def load_state(self, state: dict):
        self.last_pos = state.get("last_pos")
        self.held = list(state.get("held", []))

    def state(self) -> dict:
        return {"last_pos": self.last_pos, "held": self.held}

    def decide(self, date, nav, investable, w_now, reason):
        from ..research.stacking import _weights_for, composite, targets_at
        pos = self.ctx.pos[date]
        regime = self.regime_row(date).regime
        if self.last_pos is not None and pos - self.last_pos < self.params.every:
            # between rebalances: hold (forced engine events included, they only added turnover in research)
            return dict(date=str(date.date()), regime=regime, reason=f"hold ({reason})", targets=w_now.to_dict())
        sw = _weights_for(self.spec, self.book, self.ridge, self.P, date)
        score = composite(self.P, date, sw)
        if score.empty:
            return dict(date=str(date.date()), regime=regime, reason="no score", targets=w_now.to_dict())
        tgt, self.held = targets_at(self.spec, self.P, date, score, self.held, self.daily)
        self.last_pos = pos
        top = sw.abs().sort_values(ascending=False).index[:5]
        why = ", ".join(f"{s} {sw[s]:+.2f}" for s in top)
        return dict(date=str(date.date()), regime=regime, reason=f"rebalance ({reason}); top signal weights: {why}",
                    targets=tgt)
