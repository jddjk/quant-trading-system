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
from .model.aci import ACIState, interval_miss_rate
from .model.decile import DecileModel
from .portfolio.costs import linear_cost_rate, trade_cost
from .portfolio.optimizer import optimize_equity
from .portfolio.scoring import score
from .regime.engine import CHI2_99_DOF6, bond_choice, classify, regime_signals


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

    def train_model(self, train_end_pos: int, stride: int = 5) -> DecileModel:
        """Fit on samples whose labels are fully observed before `train_end_pos` (purged)."""
        end = self.dates[train_end_pos]
        d = self.X.index.get_level_values(0)
        keep_dates = self.dates[:train_end_pos + 1][::-1][::stride]  # stride sampling reduces label overlap
        mask = (d <= end) & d.isin(keep_dates)
        return DecileModel().fit(self.X[mask], self.y)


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
    def __init__(self, ctx: Context, model_provider, mode: str = "adjusted", state: dict | None = None):
        assert mode in ("adjusted", "raw")
        self.ctx, self.model_provider, self.mode = ctx, model_provider, mode
        st = state or {}
        self.port = Portfolio.from_dict(st["portfolio"]) if "portfolio" in st else Portfolio()
        self.aci = ACIState(**st["aci"]) if "aci" in st else ACIState()
        self.pending: dict | None = st.get("pending")
        self.last_rebal_pos: int = st.get("last_rebal_pos", -10**9)
        self.last_level: int = st.get("last_level", 0)
        self.prev_nav: float | None = st.get("prev_nav")
        self.open_preds: list = st.get("open_preds", [])     # predictions awaiting ACI scoring
        self.score_hist: list = st.get("score_hist", [])     # last forecasts for horizon smoothing
        self.ledger: list[dict] = []
        self.trades: list[dict] = []
        self.decisions: list[dict] = []
        self.pred_log: list[pd.DataFrame] = []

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
        return dict(portfolio=self.port.to_dict(), aci=self.aci.to_dict(), pending=self.pending,
                    last_rebal_pos=self.last_rebal_pos, last_level=self.last_level, prev_nav=self.prev_nav,
                    open_preds=self.open_preds, score_hist=self.score_hist)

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
        bonds = set(CFG.bond_tickers)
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

    def _update_aci(self, pos: int):
        if not self.open_preds:
            return
        model = None
        remaining = []
        for rec in self.open_preds:
            if rec["pos"] + CFG.horizon + 1 > pos:
                remaining.append(rec)
                continue
            d = self.ctx.dates[rec["pos"]]
            try:
                z = self.ctx.y.loc[d]["z"].reindex(rec["tickers"])
            except KeyError:
                continue
            ok = z.notna().values
            if ok.sum() < 5:
                continue
            P = np.array(rec["P"])[ok]
            miss = interval_miss_rate(P, np.array(rec["edges"]), z.values[ok], self.aci.alpha)
            self.aci.update(miss, int(ok.sum()))
        self.open_preds = remaining

    SMOOTH_COLS = ("mu", "cvar", "G", "alpha", "p_top")

    def _smooth(self, sc: pd.DataFrame) -> pd.DataFrame:
        """Average the last k = horizon / rebalance forecasts (overlapping-portfolio smoothing).
        Today's universe/caps/sigma are kept; only forecast columns are averaged."""
        k = max(1, CFG.horizon // CFG.rebalance_every)
        self.score_hist.append({c: sc[c].round(6).to_dict() for c in self.SMOOTH_COLS})
        self.score_hist = self.score_hist[-k:]
        out = sc.copy()
        for c in self.SMOOTH_COLS:
            hist = pd.DataFrame([h[c] for h in self.score_hist]).reindex(columns=sc.index)
            out[c] = hist.mean(axis=0, skipna=True).fillna(sc[c])
        return out

    def decide(self, date, nav: float, reason: str) -> dict:
        ctx = self.ctx
        r = ctx.regime.loc[date]
        band = CFG.regime_bands[r.regime]
        model: DecileModel = self.model_provider(date)
        try:
            Xt = ctx.X.loc[date]
        except KeyError:
            Xt = pd.DataFrame()
        px = self._last_close(date)
        investable = max(nav - self.port.dry_powder, 1.0)
        w_now = self.port.weights(px, investable)
        risk_mult = self.aci.risk_multiplier()
        E = band.equity * (1 - 0.25 * (risk_mult - 1))
        targets: dict[str, float] = {}
        info = dict(date=str(date.date()), regime=r.regime, why=r.why, risk_mult=risk_mult,
                    aci_alpha=self.aci.alpha, reason=reason, equity_budget=E)
        if model is not None and len(Xt):
            P = model.predict_proba(Xt)
            sig_h = ctx.vol20.loc[date] * np.sqrt(CFG.horizon)
            shift_flag = bool(np.isfinite(r.maha) and r.maha > CHI2_99_DOF6)
            sc = score(P, model.zbar, sig_h, ctx.align.loc[date], band, shift_flag)
            sc = self._smooth(sc)
            stock_cols = list(ctx.md.stocks.close.columns)
            cost_rate = pd.Series(linear_cost_rate(nav, ctx.adv.loc[date].reindex(sc.index).values,
                                                   ctx.vol20.loc[date].reindex(sc.index).values), index=sc.index)
            w_eq = optimize_equity(sc, ctx.rets.loc[:date, stock_cols], w_now.reindex(sc.index).dropna(),
                                   E, band, cost_rate, risk_mult,
                                   beta=ctx.beta.loc[date], beta_cap=CFG.beta_cap[r.regime])
            targets.update(w_eq.to_dict())
            self.open_preds.append(dict(pos=ctx.pos[date], tickers=list(P.index), P=P.values.round(5).tolist(),
                                        edges=list(map(float, model.edges))))
            out = sc.copy()
            out["date"] = date
            self.pred_log.append(out[["date", "mu", "cvar", "G", "alpha"]])
            info["top"] = sc.sort_values("alpha", ascending=False).head(10)[["mu", "cvar", "G", "alpha", "p_top"]].round(4)
        for b, w in bond_choice(r).items():
            targets[b] = targets.get(b, 0.0) + band.bond * w
        info["targets"] = targets
        return info

    def step(self, date):
        ctx = self.ctx
        pos = ctx.pos[date]
        reg = ctx.regime.loc[date]
        self._corporate_actions(date, reg.regime)
        self._fill(date)
        close = self._last_close(date)
        nav = self.port.value(close)
        day_ret = (nav / self.prev_nav - 1) if self.prev_nav else 0.0
        self._update_aci(pos)
        # watchdog: risk-level jump or large one-day loss forces an immediate decision
        forced = None
        if reg.level > self.last_level:
            forced = f"regime escalated to {reg.regime}"
        elif day_ret < -CFG.hard_stop_daily_dd:
            forced = f"hard-stop: daily loss {day_ret:.1%}"
        due = pos - self.last_rebal_pos >= CFG.rebalance_every
        info = None
        if forced or due:
            info = self.decide(date, nav, forced or "scheduled")
            self.pending = dict(targets=info["targets"], decided=str(date.date()), reason=info["reason"])
            self.last_rebal_pos = pos
            self.decisions.append(info)
        self.last_level = int(reg.level)
        w = self.port.weights(close, nav) if nav > 0 else pd.Series(dtype=float)
        bonds = [b for b in CFG.bond_tickers if b in w.index]
        self.ledger.append(dict(date=date, nav=nav, cash=self.port.cash, regime=reg.regime,
                                equity_w=float(w.drop(bonds, errors="ignore").sum()),
                                bond_w=float(w.reindex(bonds).sum()) if bonds else 0.0,
                                n_pos=int((w > 0).sum()), aci_alpha=self.aci.alpha))
        self.prev_nav = nav
        return info
