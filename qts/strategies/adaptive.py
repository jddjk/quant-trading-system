"""v6 family: market-state-adaptive exposure + sector money-flow tilt + (live only) news sentiment.

Market state (daily, causal, rules fixed a priori; no fitting to the backtest):
    points = [SPY > 200d MA] + [QQQ > 200d MA] + [SPY 50d MA > 200d MA] + [breadth > 55%] + [VIX < 20]
             - [VIX > 28] - [VIX term inverted] - [breadth < 35%] - [SPY 3-month return < -8%]
    breadth = share of the universe trading above its own 50-day average
    bull if points >= 4, bear if points <= 1 or the crash filter is on, otherwise sideways.
    A new state must persist `confirm_days` days (bear on a crash signal: immediately).

Per state:
    bull     : `bull_gross` exposure, concentrated (lower variance / tail penalties, wider caps); gross above 100%
               only through a 3x Nasdaq-100 ETF (TQQQ) slice, never margin
    sideways : `side_exposure`, normal penalties
    bear     : `bear_exposure` in stocks (more defensive penalties), the rest in T-bills (SHY / cash)

Sector flow ("where is the money going"): for each theme group in qts/universe.py,
    conc = log(share of universe dollar volume over 20d / over 120d)       (volume concentrating in the group)
    rr   = group's 20-day return minus the universe's
    flow = clip( z(rr) + z(conc) * sign(rr) , -2, 2 ) / 2                  (inflow with outperformance > 0,
                                                                            heavy selling with underperformance < 0)
    alpha_i += flow_k * sigma_h,i * flow(group of i)

News (qts/news): only for live decisions (the latest close, at most 4 days old), never in backtests because no
point-in-time news archive is available for free. Effect is deliberately small until it has a live record.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, replace
from datetime import date as _date

import numpy as np
import pandas as pd

from ..config import CFG
from ..universe import THEMES, TICKER_THEME
from .decile import DecileParams
from .voltarget import VolTargetParams, VolTargetStrategy

STATES = ("bear", "sideways", "bull")


@dataclass(frozen=True)
class AdaptiveParams:
    base: VolTargetParams = field(default_factory=lambda: VolTargetParams(
        selection=DecileParams(use_regime=False, beta_cap=False, model_kind="deep"),
        vol_target=False, lev_max=1.0, shock_cap=0.30, trend_filter=False))
    bull_gross: float = 1.0          # > 1 adds a TQQQ slice: gross = stocks + 3 x TQQQ weight
    side_exposure: float = 0.90
    bear_exposure: float = 0.45
    confirm_days: int = 3
    bull_risk: float = 0.5           # multiplies variance / tail penalties in bull (more concentration)
    bear_risk: float = 2.0
    bull_theta: float = 2.0          # cap boost for convex leaders in bull
    flow_k: float = 0.15             # sector-flow tilt, in units of sigma_h
    news_k: float = 0.15             # news tilt (live only)
    news_veto: float = -0.5          # no NEW buys of a name with news score at or below this (>= 2 articles)
    letf: str = "TQQQ"


class AdaptiveStrategy(VolTargetStrategy):
    def __init__(self, name: str, params: AdaptiveParams, description: str = ""):
        super().__init__(name, params.base, description)
        self.params = params
        self.ap = params
        self.mstate = "sideways"
        self.news_live = os.environ.get("QTS_NEWS", "1") != "0"

    def load_state(self, st: dict):
        super().load_state(st)
        self.mstate = st.get("mstate", "sideways")

    def state(self) -> dict:
        d = super().state()
        d["mstate"] = self.mstate
        return d

    # ---------------------------------------------------------------- pre-computation
    def prepare(self, ctx):
        super().prepare(ctx)
        cx = ctx.md.context.close.reindex(ctx.dates)
        spy, qqq = cx["SPY"], cx["QQQ"]
        close = ctx.md.stocks.close.reindex(ctx.dates)
        breadth = (close > close.rolling(50, min_periods=40).mean()).sum(1) / close.notna().sum(1).clip(lower=1)
        reg = ctx.regime.reindex(ctx.dates)
        pts = ((spy > spy.rolling(200).mean()).astype(int) + (qqq > qqq.rolling(200).mean()).astype(int)
               + (spy.rolling(50).mean() > spy.rolling(200).mean()).astype(int)
               + (breadth > 0.55).astype(int) + (reg["vix"] < 20).astype(int)
               - (reg["vix"] > 28).astype(int) - (reg["term"] > 1.0).astype(int)
               - (breadth < 0.35).astype(int) - (spy / spy.shift(63) - 1 < -0.08).astype(int))
        raw = np.where(pts >= 4, "bull", np.where(pts <= 1, "bear", "sideways"))
        out, cur, cand, run = [], "sideways", None, 0
        for d, r in zip(ctx.dates, raw):
            if bool(self.shock.get(d, False)):
                cur, cand, run = "bear", None, 0
            elif r != cur:
                run = run + 1 if r == cand else 1
                cand = r
                if run >= self.ap.confirm_days:
                    cur, cand, run = r, None, 0
            else:
                cand, run = None, 0
            out.append(cur)
        self.states = pd.Series(out, index=ctx.dates)
        self.points, self.breadth, self.raw_states = pts, breadth, pd.Series(raw, index=ctx.dates)
        # sector money flow
        dv = (ctx.md.stocks.raw_close * ctx.md.stocks.volume).reindex(ctx.dates)
        tot20, tot120 = dv.rolling(20, min_periods=10).sum().sum(1), dv.rolling(120, min_periods=60).sum().sum(1)
        r20 = close / close.shift(20) - 1
        uni = r20.mean(1)
        conc, rr = {}, {}
        for g, names in THEMES.items():
            cols = [c for c in names if c in dv.columns]
            if not cols:
                continue
            s20 = dv[cols].rolling(20, min_periods=10).sum().sum(1) / tot20
            s120 = dv[cols].rolling(120, min_periods=60).sum().sum(1) / tot120
            conc[g] = np.log((s20 / s120).replace(0, np.nan))
            rr[g] = r20[cols].mean(1) - uni
        conc, rr = pd.DataFrame(conc), pd.DataFrame(rr)
        z = lambda f: f.sub(f.mean(axis=1), axis=0).div(f.std(axis=1).replace(0, np.nan), axis=0)
        self.flow = ((z(rr) + z(conc) * np.sign(rr)).clip(-2, 2) / 2).fillna(0.0)

    # ---------------------------------------------------------------- overlays
    def _is_live(self, date) -> bool:
        return self.mode == "paper" and (_date.today() - date.date()).days <= 4

    def adjust_scores(self, date, sc: pd.DataFrame, info: dict) -> pd.DataFrame:
        sc = sc.copy()
        fl = self.flow.loc[date] if date in self.flow.index else pd.Series(dtype=float)
        f = pd.Series([float(fl.get(TICKER_THEME.get(t, ""), 0.0)) for t in sc.index], index=sc.index)
        sc["flow"] = f.round(3)
        adj = self.ap.flow_k * sc["sigma_h"] * f
        info["sector_flow"] = fl.round(3).sort_values(ascending=False).to_dict()
        from ..fees import settings as _settings
        news_w = float(_settings().get("news_weight", 1.0))
        if self.ap.news_k > 0 and news_w > 0 and self.news_live and self._is_live(date):
            try:
                from ..news import news_scores
                cands = list(sc.sort_values("alpha", ascending=False).index[:CFG.n_candidates])
                held = list(self.last_unit)
                ns = news_scores(sorted(set(cands) | set(held)), asof=date)
                s = pd.Series({t: v["score"] for t, v in ns.items()}).reindex(sc.index).fillna(0.0)
                n = pd.Series({t: v["n"] for t, v in ns.items()}).reindex(sc.index).fillna(0).astype(int)
                sc["news"], sc["news_n"] = s.round(3), n
                sc["news_headline"] = pd.Series({t: v.get("headline", "") for t, v in ns.items()}).reindex(sc.index)
                adj = adj + self.ap.news_k * news_w * sc["sigma_h"] * s
                info["news_weight"] = news_w
                veto = (s <= self.ap.news_veto) & (n >= 2) & ~sc.index.isin(held)
                if veto.any():
                    adj = adj.where(~veto, adj - 10 * sc["sigma_h"])
                    info["news_veto"] = list(sc.index[veto])
                info["news"] = {t: v for t, v in ns.items() if v["n"]}
            except Exception as e:                       # news is optional: never block a decision
                info["news_error"] = str(e)[:200]
        sc["alpha"] = sc["alpha"] + adj
        sc["mu"] = sc["mu"] + adj
        return sc

    # ---------------------------------------------------------------- decisions
    def _band(self, st: str):
        b = CFG.regime_bands["bull"]
        if st == "bull":
            return replace(b, lambda_cov=b.lambda_cov * self.ap.bull_risk, lambda_tail=b.lambda_tail * self.ap.bull_risk,
                           theta_boost=self.ap.bull_theta)
        if st == "bear":
            return replace(b, lambda_cov=b.lambda_cov * self.ap.bear_risk, lambda_tail=b.lambda_tail * self.ap.bear_risk,
                           theta_boost=0.0, beta_growth=0.5)
        return b

    def _mix(self, st: str) -> tuple[float, float]:
        """(stock weight, LETF weight) for a state; gross = stocks + 3 * letf."""
        if st == "bull":
            w_l = max(0.0, (self.ap.bull_gross - 1.0) / 2.0) if self._letf_ok() else 0.0
            return 1.0 - w_l, w_l
        return (self.ap.side_exposure if st == "sideways" else self.ap.bear_exposure), 0.0

    def _letf_ok(self, date=None) -> bool:
        ex = self.ctx.md.extra
        if ex is None or self.ap.letf not in ex.close:
            return False
        d = date or self._cur_date
        return bool(np.isfinite(ex.close[self.ap.letf].get(d, np.nan)))

    def decide(self, date, nav, investable, w_now, reason):
        self._cur_date = date
        st = str(self.states.get(date, "sideways"))
        self.mstate = st
        r = self.regime_row(date)
        risk_mult = self.cal.risk_multiplier()
        info = dict(date=str(date.date()), regime=st, why=f"market state {st} (score {int(self.points.get(date, 0))}, "
                    f"breadth {float(self.breadth.get(date, 0)):.0%}); {r.why}", risk_mult=risk_mult, reason=reason)
        eq_now = w_now.drop([self.vp.cash_vehicle, self.ap.letf], errors="ignore")
        scale = max(float(eq_now.sum()), 1e-6)
        unit = self.select_equity(date, nav, eq_now / scale, self._band(st), 1.0, "bull", risk_mult, info)
        targets: dict[str, float] = {}
        if unit is not None and len(unit):
            stocks, letf = self._mix(st)
            if bool(self.shock.get(date, False)):
                stocks, letf = min(stocks, self.vp.shock_cap), 0.0
            stocks /= risk_mult ** 0.5
            self.last_unit = unit.round(6).to_dict()
            self.shock_on = bool(self.shock.get(date, False))
            targets = (unit * stocks).to_dict()
            if letf > 0:
                targets[self.ap.letf] = letf
            idle = 1.0 - stocks - letf
            if idle > 1e-4:
                targets[self.vp.cash_vehicle] = idle
            info.update(exposure=stocks + 3 * letf, stocks=stocks, letf=letf, market_state=st)
        info["targets"] = targets
        return info

    def wants_rebalance(self, date, w_now: pd.Series):
        if not self.last_unit:
            return None
        st = str(self.states.get(date, "sideways"))
        if st != self.mstate:
            return f"market state {self.mstate} -> {st}"
        shock = bool(self.shock.get(date, False))
        if shock != self.shock_on:
            return "crash filter " + ("ON" if shock else "OFF: re-entering")
        return None
