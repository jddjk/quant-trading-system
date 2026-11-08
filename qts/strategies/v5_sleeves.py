"""Daily, long-only, retail-feasible adaptations of plan v5 (see docs/PLAN_V5_REVIEW.md).

LeadLagOUStrategy   (v5 strategy 3) : buy followers lagging their lead-lag leaders, OU entry/exit/time stops
SqueezeBreakoutStrategy (v5 strategy 2): volatility-squeeze release breakouts, chandelier ATR trailing stop
MetaKellyStrategy   (v5 section 5)  : fractional-Kelly capital allocation across sleeves, optional
                                      distribution-shift damping and drawdown circuit breaker
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..config import CFG
from ..features import indicators as ind
from ..features.v5 import lead_lag_spread, residuals
from ..regime.engine import CHI2_99_DOF6
from .base import Strategy


# ============================================================================ S3: lead-lag + OU
@dataclass(frozen=True)
class LeadLagParams:
    max_positions: int = 10
    roundtrip_cost: float = 0.0006
    hl_min: float = 1.0
    hl_max: float = 10.0
    ou_window: int = 126
    cash_vehicle: str = "SHY"


class LeadLagOUStrategy(Strategy):
    def __init__(self, name="s3_leadlag_ou", params: LeadLagParams = LeadLagParams(), description=""):
        super().__init__(name, params, description or "v5 strategy 3 (daily): lead-lag follower catch-up with OU stops")
        self.pp = params
        self.book: dict = {}          # ticker -> {"pos": entry index, "hl": half-life}

    def load_state(self, st):
        self.book = st.get("book", {})

    def state(self):
        return {"book": self.book}

    def prepare(self, ctx):
        if "_v5_ll" not in ctx.__dict__:
            eps, eps_s = residuals(ctx.md)
            ctx.__dict__["_v5_ll"] = (eps, eps_s, lead_lag_spread(eps_s))
        eps, eps_s, ll = ctx.__dict__["_v5_ll"]
        U = ll.rolling(3).sum()
        n = self.pp.ou_window
        U1 = U.shift(1)
        b = U.rolling(n, min_periods=60).cov(U1) / U1.rolling(n, min_periods=60).var()
        b = b.clip(0.01, 0.995)
        a = U.rolling(n, min_periods=60).mean() - b * U1.rolling(n, min_periods=60).mean()
        mu = a / (1 - b)
        resid_var = (U.rolling(n, min_periods=60).var() - b ** 2 * U1.rolling(n, min_periods=60).var()).clip(lower=1e-6)
        eq_std = np.sqrt(resid_var / (1 - b ** 2))
        self.z = (U - mu) / eq_std
        self.hl = np.log(2) / -np.log(b)
        self.impulse = U.diff()
        rv = eps.rolling(60, min_periods=40).std()
        c_t = self.pp.roundtrip_cost / (rv * eq_std)
        self.z_entry = 1.65 + 0.85 * c_t.clip(lower=0) ** (1 / 3) + 0.35 * self.hl / self.pp.hl_max
        self.z_exit = -0.10 + 0.50 * c_t
        try:
            elig = ctx.X.index.to_frame(index=False).assign(v=1).pivot(index="date", columns="ticker", values="v")
            self.elig = elig.reindex(index=ctx.dates, columns=U.columns).notna()
        except Exception:
            self.elig = U.notna()

    def _exits(self, date, pos):
        out = []
        for t, rec in self.book.items():
            z = self.z.at[date, t]
            held = pos - rec["pos"]
            if (not np.isfinite(z)) or z <= self.z_exit.at[date, t] or held > max(2, 1.5 * rec["hl"]) \
                    or z >= rec["z_entry"] + 1.65:
                out.append(t)
        return out

    def _entries(self, date):
        z, ze, hl, imp = self.z.loc[date], self.z_entry.loc[date], self.hl.loc[date], self.impulse.loc[date]
        ok = (z >= ze) & hl.between(self.pp.hl_min, self.pp.hl_max) & (imp > 0) & self.elig.loc[date]
        cand = (z - ze)[ok].sort_values(ascending=False)
        return [t for t in cand.index if t not in self.book]

    def decide(self, date, nav, investable, w_now, reason):
        pos = self.ctx.pos[date]
        for t in self._exits(date, pos):
            self.book.pop(t, None)
        for t in self._entries(date)[: max(0, self.pp.max_positions - len(self.book))]:
            self.book[t] = {"pos": pos, "hl": float(self.hl.at[date, t]), "z_entry": float(self.z_entry.at[date, t])}
        w = 1.0 / self.pp.max_positions
        targets = {t: w for t in self.book}
        idle = 1.0 - w * len(self.book)
        if idle > 1e-6:
            targets[self.pp.cash_vehicle] = idle
        return dict(date=str(date.date()), reason=reason, targets=targets, n=len(self.book))

    def wants_rebalance(self, date, w_now):
        pos = self.ctx.pos[date]
        if self._exits(date, pos):
            return "OU exit"
        if len(self.book) < self.pp.max_positions and self._entries(date):
            return "OU entry"
        return None


# ============================================================================ S2: squeeze breakout
@dataclass(frozen=True)
class SqueezeParams:
    max_positions: int = 10
    rvol_min: float = 1.5
    chandelier_atr: float = 3.0
    time_stop: int = 40
    cash_vehicle: str = "SHY"


class SqueezeBreakoutStrategy(Strategy):
    def __init__(self, name="s2_squeeze_breakout", params: SqueezeParams = SqueezeParams(), description=""):
        super().__init__(name, params, description or "v5 strategy 2 (daily): squeeze-release breakout, chandelier stop")
        self.pp = params
        self.book: dict = {}

    def load_state(self, st):
        self.book = st.get("book", {})

    def state(self):
        return {"book": self.book}

    def prepare(self, ctx):
        p = ctx.md.stocks
        h, l, c, v = p.high, p.low, p.close, p.volume
        lo, mid, up = ind.bollinger(c)
        klo, kup = ind.keltner(h, l, c)
        sq = ((lo > klo) & (up < kup)).astype(float)
        self.release = (sq.shift(1).rolling(5).sum() >= 3) & (sq == 0) & (c > up)
        self.rvol = v / v.rolling(20).mean()
        self.trend = c > c.rolling(50).mean()
        self.atr = ind.atr(h, l, c, 22)
        self.close, self.low, self.sma20 = c, l, mid

    def _exits(self, date, pos):
        out = []
        for t, rec in self.book.items():
            c = self.close.at[date, t]
            hi = max(rec["hi"], c) if np.isfinite(c) else rec["hi"]
            rec["hi"] = hi
            stop = max(rec["stop0"], hi - self.pp.chandelier_atr * self.atr.at[date, t])
            if (not np.isfinite(c)) or c < stop or pos - rec["pos"] > self.pp.time_stop:
                out.append(t)
        return out

    def _entries(self, date):
        ok = self.release.loc[date] & (self.rvol.loc[date] >= self.pp.rvol_min) & self.trend.loc[date]
        return [t for t in self.rvol.loc[date][ok].sort_values(ascending=False).index if t not in self.book]

    def decide(self, date, nav, investable, w_now, reason):
        pos = self.ctx.pos[date]
        for t in self._exits(date, pos):
            self.book.pop(t, None)
        for t in self._entries(date)[: max(0, self.pp.max_positions - len(self.book))]:
            self.book[t] = {"pos": pos, "hi": float(self.close.at[date, t]),
                            "stop0": float(min(self.low.at[date, t], self.sma20.at[date, t]))}
        w = 1.0 / self.pp.max_positions
        targets = {t: w for t in self.book}
        idle = 1.0 - w * len(self.book)
        if idle > 1e-6:
            targets[self.pp.cash_vehicle] = idle
        return dict(date=str(date.date()), reason=reason, targets=targets, n=len(self.book))

    def wants_rebalance(self, date, w_now):
        pos = self.ctx.pos[date]
        if self._exits(date, pos):
            return "chandelier/time exit"
        if len(self.book) < self.pp.max_positions and self._entries(date):
            return "squeeze breakout entry"
        return None


# ============================================================================ meta allocator
@dataclass(frozen=True)
class MetaParams:
    kelly_fraction: float = 0.25        # quarter-Kelly (plan v5)
    lookback: int = 252
    caps: tuple = (1.0, 0.5, 0.5, 0.5)  # max capital per sleeve, in sleeve order
    shift_damping: bool = True          # gamma = exp(-kappa * max(0, D_shift - tau))
    kappa: float = 1.8
    tau: float = 1.0                    # D_shift normalised so 1.0 = 99% chi-square threshold
    dd_breaker: float = 0.0             # e.g. 0.15: halve sleeves while meta NAV is >15% below its 63d high
    cash_vehicle: str = "SHY"


class MetaKellyStrategy(Strategy):
    """Runs sleeve strategies as shadow books and allocates capital among them each decision."""

    def __init__(self, name: str, sleeves: list[tuple[str, Strategy]], params: MetaParams = MetaParams(),
                 description: str = ""):
        super().__init__(name, params, description)
        self.sleeves = sleeves
        self.mp = params
        self.sleeve_w: dict = {k: {} for k, _ in sleeves}
        self.sleeve_ret: dict = {k: [] for k, _ in sleeves}
        self.meta_nav: list = []
        self.alloc: dict = {}

    def config(self) -> dict:
        d = super().config()
        d["sleeves"] = {k: s.config() for k, s in self.sleeves}
        return d

    def bind(self, ctx, mode, first_test_pos=None, model_dir=None, state=None):
        st = state or {}
        for k, s in self.sleeves:
            s.bind(ctx, mode, first_test_pos=first_test_pos,
                   model_dir=(model_dir / k) if model_dir else None, state=st.get("sleeves", {}).get(k))
        return super().bind(ctx, mode, first_test_pos, model_dir, st.get("meta"))

    def load_state(self, st):
        self.sleeve_w = st.get("sleeve_w", self.sleeve_w)
        self.sleeve_ret = st.get("sleeve_ret", self.sleeve_ret)
        self.meta_nav = st.get("meta_nav", [])
        self.alloc = st.get("alloc", {})

    def state(self):
        return {"meta": dict(sleeve_w=self.sleeve_w, sleeve_ret={k: v[-self.mp.lookback:] for k, v in self.sleeve_ret.items()},
                             meta_nav=self.meta_nav[-80:], alloc=self.alloc),
                "sleeves": {k: s.state() for k, s in self.sleeves}}

    @property
    def pred_log(self):
        out = []
        for _, s in self.sleeves:
            out += getattr(s, "pred_log", [])
        return out

    @pred_log.setter
    def pred_log(self, v):
        pass

    def on_day(self, date, pos):
        r = self.ctx.rets.loc[date]
        for k, s in self.sleeves:
            w = self.sleeve_w.get(k, {})
            self.sleeve_ret[k].append(float(sum(wt * (r.get(t, 0.0) if np.isfinite(r.get(t, np.nan)) else 0.0)
                                                for t, wt in w.items())))
            self.sleeve_ret[k] = self.sleeve_ret[k][-self.mp.lookback - 5:]
            s.on_day(date, pos)
        a = self.alloc or {}
        day = sum(a.get(k, 0.0) * self.sleeve_ret[k][-1] for k, _ in self.sleeves)
        self.meta_nav.append((self.meta_nav[-1] if self.meta_nav else 1.0) * (1 + day))
        self.meta_nav = self.meta_nav[-80:]

    def d_shift(self, date) -> float:
        m = self.ctx.regime.at[date, "maha"]
        return float(m / CHI2_99_DOF6) if np.isfinite(m) else 0.0

    def allocate(self, date) -> dict:
        tb = 0.04 / 252
        raw = {}
        for (k, _), cap in zip(self.sleeves, self.mp.caps):
            x = np.array(self.sleeve_ret[k][-self.mp.lookback:])
            if len(x) < 126:
                raw[k] = cap / len(self.sleeves) * 2            # warm-up: half of equal caps
                continue
            mu, var = (x.mean() - tb) * 252, x.var() * 252
            raw[k] = float(np.clip(self.mp.kelly_fraction * mu / max(var, 1e-6), 0.0, cap))
        tot = sum(raw.values())
        if tot > 1.0:
            raw = {k: v / tot for k, v in raw.items()}
        g = 1.0
        if self.mp.shift_damping:
            g = float(np.exp(-self.mp.kappa * max(0.0, self.d_shift(date) - self.mp.tau)))
        if self.mp.dd_breaker > 0 and len(self.meta_nav) > 5:
            if self.meta_nav[-1] / max(self.meta_nav[-63:]) - 1 < -self.mp.dd_breaker:
                g *= 0.5
        return {k: v * g for k, v in raw.items()}

    def decide(self, date, nav, investable, w_now, reason):
        targets: dict[str, float] = {}
        for k, s in self.sleeves:
            own = pd.Series(self.sleeve_w.get(k, {}), dtype=float)
            info = s.decide(date, nav, investable, own, reason)
            self.sleeve_w[k] = {t: float(w) for t, w in info["targets"].items()}
        self.alloc = self.allocate(date)
        for k, _ in self.sleeves:
            for t, w in self.sleeve_w[k].items():
                targets[t] = targets.get(t, 0.0) + self.alloc[k] * w
        idle = 1.0 - sum(self.alloc.values())
        if idle > 1e-6:
            targets[self.mp.cash_vehicle] = targets.get(self.mp.cash_vehicle, 0.0) + idle
        return dict(date=str(date.date()), reason=reason, targets=targets,
                    alloc={k: round(v, 3) for k, v in self.alloc.items()}, d_shift=round(self.d_shift(date), 2))

    def wants_rebalance(self, date, w_now):
        for k, s in self.sleeves:
            hook = getattr(s, "wants_rebalance", None)
            if hook is not None:
                r = hook(date, pd.Series(self.sleeve_w.get(k, {}), dtype=float))
                if r:
                    return f"{k}: {r}"
        return None

    def financing_rate(self, date):
        for _, s in self.sleeves:
            f = getattr(s, "financing_rate", None)
            if f is not None:
                return f(date)
        return 0.055
