"""Event-driven engine shared by the backtest and the forward paper trader.

Timeline for each trading day t:
  1. corporate actions (raw mode): splits, dividends (DRIP / dry-powder rule)
  2. fill orders decided at close t-1 at today's OPEN (+ spread + sqrt impact)
  3. mark to market at CLOSE
  4. update ACI with labels that became observable
  5. regime + hard-stop watchdog
  6. if rebalance due (weekly) or forced: decide new targets -> pending for t+1 open
No information from after close t is used for a decision made at t.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .config import CFG
from .data.store import MarketData
from .features.build import build_features, build_labels
from .portfolio.costs import trade_cost
from .regime.engine import classify, regime_signals


# --------------------------------------------------------------------------- context
@dataclass
class Context:
    md: MarketData
    X: pd.DataFrame
    align: pd.DataFrame
    vol20: pd.DataFrame
    y: pd.DataFrame
    regime: pd.DataFrame
    rets: pd.DataFrame          # daily total returns, stocks + bonds
    adv: pd.DataFrame           # 20d average dollar volume
    beta: pd.DataFrame          # 126d rolling beta to SPY
    dates: pd.DatetimeIndex
    pos: dict

    @classmethod
    def build(cls, md: MarketData) -> "Context":
        X, raw = build_features(md)
        y = build_labels(md, raw["vol20"])
        reg = classify(regime_signals(md))
        closes = pd.concat([md.stocks.close, md.bonds.close], axis=1)
        rets = closes.pct_change(fill_method=None)
        dv = pd.concat([md.stocks.raw_close * md.stocks.volume, md.bonds.raw_close * md.bonds.volume], axis=1)
        adv = dv.rolling(20, min_periods=5).mean()
        dates = md.stocks.close.index
        from .features.indicators import rolling_beta
        beta = rolling_beta(md.stocks.close.pct_change(fill_method=None), md.context.close["SPY"].pct_change())
        return cls(md, X, raw["align_A"], raw["vol20"], y, reg, rets, adv, beta, dates,
                   {d: i for i, d in enumerate(dates)})


# --------------------------------------------------------------------------- portfolio
@dataclass
class Portfolio:
    cash: float = CFG.nav0
    shares: dict = field(default_factory=dict)
    dry_powder: float = 0.0

    def value(self, px: pd.Series) -> float:
        return self.cash + sum(s * px.get(t, np.nan) for t, s in self.shares.items() if s and np.isfinite(px.get(t, np.nan)))

    def weights(self, px: pd.Series, nav: float) -> pd.Series:
        w = {t: s * px[t] / nav for t, s in self.shares.items() if s and t in px and np.isfinite(px[t])}
        return pd.Series(w, dtype=float)

    def to_dict(self):
        return dict(cash=self.cash, shares={k: v for k, v in self.shares.items() if abs(v) > 1e-9},
                    dry_powder=self.dry_powder)

    @classmethod
    def from_dict(cls, d):
        return cls(d["cash"], dict(d["shares"]), d.get("dry_powder", 0.0))


# --------------------------------------------------------------------------- engine
class Engine:
    """Account + execution simulator. Strategy logic is delegated to a `Strategy` plug-in."""

    def __init__(self, ctx: Context, strategy, mode: str = "adjusted", state: dict | None = None):
        assert mode in ("adjusted", "raw")
        self.ctx, self.strategy, self.mode = ctx, strategy, mode
        st = state or {}
        self.port = Portfolio.from_dict(st["portfolio"]) if "portfolio" in st else Portfolio()
        self.pending: dict | None = st.get("pending")
        self.last_rebal_pos: int = st.get("last_rebal_pos", -10**9)
        self.last_level: int = st.get("last_level", 0)
        self.prev_nav: float | None = st.get("prev_nav")
        self.ledger: list[dict] = []
        self.trades: list[dict] = []
        self.decisions: list[dict] = []
        self.record_weights = False               # research: keep daily weights for attribution
        self.weights_log: list[tuple] = []

    @property
    def pred_log(self):
        return self.strategy.pred_log

    # ---- prices
    def _px(self, field_: str, date) -> pd.Series:
        md = self.ctx.md
        if self.mode == "adjusted":
            s, b = getattr(md.stocks, field_).loc[date], getattr(md.bonds, field_).loc[date]
        else:
            raw = "raw_open" if field_ == "open" else "raw_close"
            s, b = getattr(md.stocks, raw).loc[date], getattr(md.bonds, raw).loc[date]
        return pd.concat([s, b])

    def _last_close(self, date) -> pd.Series:
        md = self.ctx.md
        f = "close" if self.mode == "adjusted" else "raw_close"
        c = pd.concat([getattr(md.stocks, f).loc[:date], getattr(md.bonds, f).loc[:date]], axis=1)
        return c.ffill().iloc[-1]

    def state(self) -> dict:
        return dict(portfolio=self.port.to_dict(), pending=self.pending, last_rebal_pos=self.last_rebal_pos,
                    last_level=self.last_level, prev_nav=self.prev_nav)

    # ---- steps
    def _corporate_actions(self, date, regime: str):
        if self.mode != "raw":
            return
        md = self.ctx.md
        spl = pd.concat([md.stocks.splits.loc[date], md.bonds.splits.loc[date]])
        div = pd.concat([md.stocks.dividends.loc[date], md.bonds.dividends.loc[date]])
        for t in list(self.port.shares):
            r = spl.get(t, 0.0)
            if r and np.isfinite(r) and r > 0:
                self.port.shares[t] *= r
                self.trades.append(dict(date=date, ticker=t, side="SPLIT", shares=r, price=np.nan, cost=0.0))
            d = div.get(t, 0.0)
            if d and np.isfinite(d) and d > 0:
                amt = self.port.shares[t] * d
                self.port.cash += amt
                band = CFG.regime_bands[regime]
                if not band.drip_reinvest:
                    self.port.dry_powder += amt    # shock regime: keep as dry powder
                self.trades.append(dict(date=date, ticker=t, side="DIV", shares=self.port.shares[t],
                                        price=d, cost=0.0))
        if regime == "bull":
            self.port.dry_powder = 0.0              # release reserves when risk-on returns

    def _fill(self, date):
        if not self.pending:
            return
        o = self._px("open", date)
        ref = self._last_close(date)
        px = o.where(np.isfinite(o), np.nan)
        nav = self.port.cash + sum(s * (px.get(t) if np.isfinite(px.get(t, np.nan)) else ref.get(t, 0.0))
                                   for t, s in self.port.shares.items())
        investable = nav - self.port.dry_powder
        tgt = pd.Series(self.pending["targets"], dtype=float)
        names = set(tgt.index) | {t for t, s in self.port.shares.items() if s}
        vol = self.ctx.vol20.reindex(columns=list(names)).loc[:date].iloc[-1] if len(names) else pd.Series(dtype=float)
        adv = self.ctx.adv.reindex(columns=list(names)).loc[:date].iloc[-1] if len(names) else pd.Series(dtype=float)
        bonds = set(CFG.fund_tickers)
        # sells first, then buys (so cash is available)
        orders = []
        for t in names:
            p = px.get(t, np.nan)
            if not np.isfinite(p) or p <= 0:
                continue  # halted / no data: keep position
            cur = self.port.shares.get(t, 0.0)
            want = tgt.get(t, 0.0) * investable / p
            dsh = want - cur
            if abs(dsh * p) < CFG.min_trade_frac * nav and tgt.get(t, 0.0) > 0:
                continue
            if abs(dsh) < 1e-9:
                continue
            orders.append((dsh, t, p))
        for dsh, t, p in sorted(orders):
            sd = vol.get(t, 0.01) if t not in bonds else 0.005
            c = trade_cost(dsh * p, adv.get(t, np.nan), sd, is_bond=t in bonds)
            self.port.cash -= dsh * p + c
            self.port.shares[t] = self.port.shares.get(t, 0.0) + dsh
            if abs(self.port.shares[t]) < 1e-9:
                self.port.shares.pop(t)
            self.trades.append(dict(date=date, ticker=t, side="BUY" if dsh > 0 else "SELL",
                                    shares=dsh, price=p, cost=c, reason=self.pending.get("reason", "")))
        self.pending = None

    def step(self, date):
        ctx = self.ctx
        pos = ctx.pos[date]
        reg = ctx.regime.loc[date]
        self._corporate_actions(date, reg.regime)
        self._fill(date)
        fin = getattr(self.strategy, "financing_rate", None)   # opt-in: leveraged strategies pay margin interest
        if fin is not None and self.port.cash < 0:
            self.port.cash *= 1 + fin(date) / 252
        close = self._last_close(date)
        nav = self.port.value(close)
        day_ret = (nav / self.prev_nav - 1) if self.prev_nav else 0.0
        self.strategy.on_day(date, pos)
        # watchdog: risk-level jump or large one-day loss forces an immediate decision
        forced = None
        if reg.level > self.last_level:
            forced = f"regime escalated to {reg.regime}"
        elif day_ret < -CFG.hard_stop_daily_dd:
            forced = f"hard-stop: daily loss {day_ret:.1%}"
        hook = getattr(self.strategy, "wants_rebalance", None)    # opt-in: strategy-driven off-schedule trades
        if not forced and hook is not None and not self.pending:
            forced = hook(date, self.port.weights(close, max(nav - self.port.dry_powder, 1.0)))
        due = pos - self.last_rebal_pos >= CFG.rebalance_every
        info = None
        if forced or due:
            investable = max(nav - self.port.dry_powder, 1.0)
            w_now = self.port.weights(close, investable)
            info = self.strategy.decide(date, nav, investable, w_now, forced or "scheduled")
            self.pending = dict(targets=info["targets"], decided=str(date.date()), reason=info["reason"])
            self.last_rebal_pos = pos
            self.decisions.append(info)
        self.last_level = int(reg.level)
        w = self.port.weights(close, nav) if nav > 0 else pd.Series(dtype=float)
        bonds = [b for b in CFG.bond_tickers if b in w.index]
        self.ledger.append(dict(date=date, nav=nav, cash=self.port.cash, regime=reg.regime,
                                equity_w=float(w.drop(bonds, errors="ignore").sum()),
                                bond_w=float(w.reindex(bonds).sum()) if bonds else 0.0,
                                n_pos=int((w > 0).sum())))
        if self.record_weights:
            self.weights_log.append((date, w.to_dict()))
        self.prev_nav = nav
        return info
