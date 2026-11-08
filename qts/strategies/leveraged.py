"""High-risk tiers: ML stock core + theme-diversified leveraged-ETF sleeve.

Sleeve rules (fixed a priori, standard in the leveraged-ETF literature):
  * a theme is eligible only while its product trades above its own `trend_ma`-day average
    (daily-reset leveraged ETFs decay badly in falling/choppy markets; trend-following is the
    usual defence, e.g. Gayed & Bilello 2016);
  * eligible themes are ranked by average 3/6/12-month momentum; the top `n_themes` with positive
    momentum are held, weighted by inverse 60-day volatility, each capped at `max_theme`;
  * per theme the most liquid product near `leverage` is chosen and its weight scaled so the
    theme's exposure equals `leverage` x its base weight;
  * capital not allocated (themes not trending) sits in SHY (T-bills);
  * a held product that breaks below its trend line is sold at the next open (daily check).

Effective gross exposure ~= core_weight + sleeve_weight * leverage * (fraction of themes trending).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..config import CFG
from ..letf import LETF_LEVERAGE, LETF_THEMES
from .decile import DecileParams, DecileStrategy


@dataclass(frozen=True)
class LevParams:
    selection: DecileParams = field(default_factory=lambda: DecileParams(use_regime=False, beta_cap=False))
    core_weight: float = 0.7         # fraction of NAV in the ML stock book (1.0x)
    sleeve_weight: float = 0.3       # fraction of NAV in the leveraged-ETF sleeve
    leverage: float = 2.0            # target exposure multiple of the sleeve's products
    n_themes: int = 5
    max_theme: float = 0.30          # cap per theme as a fraction of the sleeve
    trend_ma: int = 200
    min_adv: float = 2e6             # skip products trading < $2M/day
    cash_vehicle: str = "SHY"


class LeveragedThemeStrategy(DecileStrategy):
    def __init__(self, name: str, params: LevParams, description: str = ""):
        super().__init__(name, params.selection, description)
        self.params = params
        self.lp = params
        self.last_sleeve: dict = {}

    def load_state(self, st: dict):
        super().load_state(st)
        self.last_sleeve = st.get("last_sleeve", {})

    def state(self) -> dict:
        d = super().state()
        d["last_sleeve"] = self.last_sleeve
        return d

    def prepare(self, ctx):
        ex = ctx.md.extra
        if ex is None:
            self.px = pd.DataFrame(index=ctx.dates)
            return
        self.px = ex.close.reindex(ctx.dates)
        self.ma = self.px.rolling(self.lp.trend_ma, min_periods=self.lp.trend_ma).mean()
        self.mom = sum(self.px / self.px.shift(n) - 1 for n in (63, 126, 252)) / 3
        self.vol = self.px.pct_change(fill_method=None).rolling(60, min_periods=40).std() * np.sqrt(252)
        self.adv = ctx.adv.reindex(columns=self.px.columns)

    # ---------------------------------------------------------------- sleeve
    def _product(self, theme: str, date) -> str | None:
        """Liquid product with history, preferring the one closest to the target leverage."""
        opts = sorted(LETF_THEMES[theme].items(), key=lambda kv: (abs(kv[0] - self.lp.leverage), -kv[0]))
        for L, t in opts:
            if t in self.px and np.isfinite(self.ma.at[date, t]) and np.isfinite(self.mom.at[date, t]) \
                    and float(self.adv.at[date, t] if t in self.adv else 0) >= self.lp.min_adv:
                return t
        return None

    def sleeve(self, date) -> dict[str, float]:
        """Weights (fractions of the sleeve) per product, already scaled to the target leverage."""
        if self.px.empty or date not in self.px.index:
            return {}
        cands = []
        for theme in LETF_THEMES:
            t = self._product(theme, date)
            if t is None:
                continue
            p, ma, m, v = self.px.at[date, t], self.ma.at[date, t], self.mom.at[date, t], self.vol.at[date, t]
            if p > ma and m > 0 and np.isfinite(v) and v > 0:
                # vol of the *theme exposure at target leverage*, for inverse-vol weighting
                cands.append((m, theme, t, v / LETF_LEVERAGE[t] * self.lp.leverage))
        top = sorted(cands, reverse=True)[: self.lp.n_themes]
        if not top:
            return {}
        inv = np.array([1 / v for *_, v in top])
        base = inv / inv.sum() * (len(top) / self.lp.n_themes)        # empty slots stay in T-bills
        base = np.minimum(base, self.lp.max_theme)
        # capital per product = base weight x min(target/product leverage, 1): never more capital than the
        # theme's share (a 2x product in a 3x tier simply gives that theme 2x exposure; no hidden margin)
        return {t: float(b * min(self.lp.leverage / LETF_LEVERAGE[t], 1.0)) for b, (_, _, t, _) in zip(base, top)}

    # ---------------------------------------------------------------- decision
    def decide(self, date, nav, investable, w_now, reason):
        info = dict(date=str(date.date()), regime=self.regime_row(date).regime, reason=reason)
        targets: dict[str, float] = {}
        core_alloc = 0.0
        if self.lp.core_weight > 0:
            band = CFG.regime_bands["bull"]
            core_now = w_now.reindex(self.ctx.md.stocks.close.columns).dropna()
            core = self.select_equity(date, nav, core_now, band, self.lp.core_weight, "bull",
                                      self.cal.risk_multiplier(), info)
            if core is not None:
                targets.update(core.to_dict())
                core_alloc = float(core.sum())
        sl = self.sleeve(date)
        self.last_sleeve = {k: round(v, 6) for k, v in sl.items()}
        for t, w in sl.items():
            targets[t] = targets.get(t, 0.0) + self.lp.sleeve_weight * w
        idle = (self.lp.core_weight - core_alloc) + self.lp.sleeve_weight * (1 - sum(sl.values()))
        if idle > 1e-4:
            targets[self.lp.cash_vehicle] = targets.get(self.lp.cash_vehicle, 0.0) + idle
        gross = sum(w * LETF_LEVERAGE.get(t, 1.0) for t, w in targets.items() if t != self.lp.cash_vehicle)
        info.update(targets=targets, sleeve={t: round(w, 4) for t, w in sl.items()}, gross_exposure=round(gross, 3))
        return info

    def wants_rebalance(self, date, w_now: pd.Series):
        """Sell a held leveraged ETF at the next open as soon as it breaks its trend line."""
        for t in self.last_sleeve:
            if t in self.px and date in self.px.index:
                p, ma = self.px.at[date, t], self.ma.at[date, t]
                if np.isfinite(p) and np.isfinite(ma) and p < ma and w_now.get(t, 0) > 0:
                    return f"{t} broke its {self.lp.trend_ma}-day trend"
        return None
