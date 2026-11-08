"""v3 family: ML stock selection + continuous volatility targeting + fast crash filter.

Motivation (see reports/DIAGNOSTICS.md): the slow, discrete regime bands of v1/v2 cost more
return in re-entry lag than they saved in drawdowns, and the long-duration bond sleeve lost
money in the 2022 rate shock. v3 keeps the stock-selection engine and replaces exposure
management with:

  E_t = clip( sigma_target / sigma_book_t , e_min , lev_max )      (volatility targeting)
  sigma_book_t = max( 20d , 63d ) ex-ante vol of the selected book (fast to cut, slow to lever)
  E_t <- min(E_t, shock_cap) while the raw shock signal is on        (crash filter, no hysteresis
                                                                      beyond `shock_exit_days`)
Uninvested capital sits in SHY (T-bills proxy). E_t > 1 is financed on margin at
T-bill + borrow_spread (charged daily by the engine).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..config import CFG
from ..data.store import _cached_panel
from ..data.yahoo import YahooProvider
from ..regime.engine import raw_level
from .decile import DecileParams, DecileStrategy


@dataclass(frozen=True)
class VolTargetParams:
    selection: DecileParams = field(default_factory=lambda: DecileParams(use_regime=False, beta_cap=False))
    vol_target: bool = True          # False: constant exposure = lev_max (no volatility scaling)
    sigma_target: float = 0.22       # ~ long-run QQQ volatility: "QQQ-like risk"
    lev_max: float = 1.0             # 1.0 = never borrow
    e_min: float = 0.25
    shock_cap: float = 0.30
    shock_exit_days: int = 2
    cash_vehicle: str = "SHY"
    rebalance_band: float = 0.15     # off-schedule trade if exposure drifts >15% from target
    borrow_spread: float = 0.015     # margin rate = 13-week T-bill + spread
    trend_filter: bool = False       # slow filter: SPY and QQQ both below 200d MA -> exposure x trend_cut
    trend_cut: float = 0.5


class VolTargetStrategy(DecileStrategy):
    def __init__(self, name: str, params: VolTargetParams, description: str = ""):
        super().__init__(name, params.selection, description)
        self.params = params              # fingerprint covers the full v3 parameter set
        self.vp = params
        self.last_unit: dict = {}
        self.shock_on = False

    # ---------------------------------------------------------------- state
    def load_state(self, st: dict):
        super().load_state(st)
        self.last_unit = st.get("last_unit", {})
        self.shock_on = st.get("shock_on", False)

    def state(self) -> dict:
        d = super().state()
        d.update(last_unit=self.last_unit, shock_on=self.shock_on)
        return d

    # ---------------------------------------------------------------- data
    def prepare(self, ctx):
        reg = ctx.regime
        raw = pd.Series([raw_level(r)[0] if not r[["vix", "term", "spy_200"]].isna().any() else 0
                         for _, r in reg.iterrows()], index=reg.index)
        on, run, out = False, 0, []
        for lv in raw.values:
            if lv >= 2:
                on, run = True, 0
            elif on:
                run += 1
                if run >= self.vp.shock_exit_days:
                    on = False
            out.append(on)
        self.shock = pd.Series(out, index=reg.index)
        cx = ctx.md.context.close
        below = lambda t: cx[t] < cx[t].rolling(200).mean()
        self.trend_off = (below("SPY") & below("QQQ")).reindex(ctx.dates).fillna(False)
        try:
            if os.environ.get("QTS_OFFLINE"):
                raise RuntimeError("offline mode")
            irx = _cached_panel("irx", ["^IRX"], CFG.start, 12.0, YahooProvider()).close["^IRX"]
            self.tbill = (irx / 100).reindex(ctx.dates).ffill().fillna(0.04)
        except Exception as e:
            if not os.environ.get("QTS_OFFLINE"):
                print(f"[{self.name}] T-bill data unavailable ({e}); assuming 4%")
            self.tbill = pd.Series(0.04, index=ctx.dates)

    def financing_rate(self, date) -> float:
        return float(self.tbill.get(date, 0.04)) + self.vp.borrow_spread

    # ---------------------------------------------------------------- exposure
    def book_vol(self, date, unit: pd.Series) -> float:
        names = [t for t in unit.index if t in self.ctx.rets.columns]
        if not names:
            return 0.2
        R = self.ctx.rets.loc[:date, names].fillna(0.0)
        w = unit.reindex(names).fillna(0.0).values
        vols = []
        for n in (20, 63):
            C = np.cov(R.iloc[-n:].values.T) if len(names) > 1 else np.array([[R.iloc[-n:].values.var()]])
            vols.append(float(np.sqrt(max(w @ C @ w, 1e-10) * 252)))
        return max(vols)

    def target_exposure(self, date, unit: pd.Series) -> float:
        if self.vp.vol_target:
            E = self.vp.sigma_target / max(self.book_vol(date, unit), 1e-6)
            E = float(np.clip(E, self.vp.e_min, self.vp.lev_max))
        else:
            E = float(self.vp.lev_max)
        if bool(self.shock.get(date, False)):
            E = min(E, self.vp.shock_cap)
        if self.vp.trend_filter and bool(self.trend_off.get(date, False)):
            E *= self.vp.trend_cut
        return E

    # ---------------------------------------------------------------- decisions
    def decide(self, date, nav, investable, w_now, reason):
        r = self.regime_row(date)
        band = CFG.regime_bands["bull"]     # selection uses risk-on penalties; exposure is set below
        risk_mult = self.cal.risk_multiplier()
        info = dict(date=str(date.date()), regime=r.regime, why=r.why, risk_mult=risk_mult, reason=reason)
        eq_now = w_now.drop([self.vp.cash_vehicle], errors="ignore")
        scale = max(float(eq_now.sum()), 1e-6)
        unit = self.select_equity(date, nav, eq_now / scale, band, 1.0, "bull", risk_mult, info)
        targets: dict[str, float] = {}
        if unit is not None and len(unit):
            E = self.target_exposure(date, unit) / risk_mult ** 0.5
            self.last_unit = unit.round(6).to_dict()
            self.shock_on = bool(self.shock.get(date, False)) and self.vp.shock_cap < 1
            targets = (unit * E).to_dict()
            info.update(exposure=E, book_vol=self.book_vol(date, unit), shock=self.shock_on)
            if E < 1:
                targets[self.vp.cash_vehicle] = targets.get(self.vp.cash_vehicle, 0.0) + (1 - E)
        info["targets"] = targets
        return info

    def wants_rebalance(self, date, w_now: pd.Series):
        if not self.last_unit:
            return None
        shock = bool(self.shock.get(date, False)) and self.vp.shock_cap < 1
        if shock != self.shock_on:
            return "crash filter " + ("ON" if shock else "OFF: re-entering")
        unit = pd.Series(self.last_unit)
        target = self.target_exposure(date, unit)
        cur = float(w_now.drop([self.vp.cash_vehicle], errors="ignore").sum())
        if target > 0 and abs(cur - target) / target > self.vp.rebalance_band:
            return f"exposure drift {cur:.2f} -> {target:.2f}"
        return None
