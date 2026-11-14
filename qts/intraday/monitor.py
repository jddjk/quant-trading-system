"""Real-time risk monitor for the real account (tick level, every Toss session incl. the overnight day market).

    qts broker intraday          (the autopilot keeps it running when enabled in the dashboard)

What it does every ~2 seconds (Toss /prices + /trades polling; Toss has no streaming API):
  * online volatility per held product from tick-to-tick returns (EWMA with a 30-minute time constant),
    blended with the 20-day volatility (risk uses the larger: fast to see danger, slow to relax)
  * per position: value, P&L today (vs. previous close) and vs. your average price, expected 1-day return
    given the daily model's state (historical averages, reports/MACRO_LETF.md), 1-day 95% VaR / expected
    shortfall, and reward-to-risk = expected return / expected shortfall
  * the probability that today's close flips the daily trend signal (QQQ vs. its 200-day average), from the
    live price, live volatility and the time left until the close
  * optional catastrophe breaker: if a held product falls more than `breaker_pct` below the previous close,
    sell it (whole-share limit orders, any allowed session) and do not re-buy until the next day.
It does NOT trade on short-term signals: in tests (reports/INTRADAY.md) every intraday trading overlay
lowered returns, even before costs, because intraday moves in leveraged ETFs tend to reverse.
"""
from __future__ import annotations

import json
import math
import time
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np

from ..config import ROOT

NY = ZoneInfo("America/New_York")
YEAR_S = 252 * 6.5 * 3600            # trading seconds per year (regular-session convention)
# historical annualised log excess return by state (2002-2026, reports/MACRO_LETF.md section 2)
MU = {("TQQQ", "up"): 0.22, ("TQQQ", "down"): -0.23, ("TQQQ", "stagflation"): -0.32,
      ("TMF", "deflation"): 0.34, ("TMF", "other"): -0.05, ("UGL", "stagflation"): 0.02, ("UGL", "other"): 0.09}
Z95, ES95 = 1.645, 2.063


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


class OnlineVol:
    """EWMA of squared log returns per unit time, exponential decay in seconds (irregular ticks)."""

    def __init__(self, tau_s: float = 1800.0, prior_ann: float = 0.6):
        self.tau, self.v, self.last_t, self.last_p = tau_s, prior_ann ** 2 / YEAR_S, None, None

    def update(self, t: float, p: float):
        if self.last_t is not None and p > 0 and self.last_p > 0 and t > self.last_t:
            dt = t - self.last_t
            r = math.log(p / self.last_p)
            a = math.exp(-dt / self.tau)
            self.v = a * self.v + (1 - a) * (r * r / dt)
        if self.last_t is None or t >= self.last_t:
            self.last_t, self.last_p = t, p

    @property
    def ann(self) -> float:
        return math.sqrt(max(self.v, 0.0) * YEAR_S)


def seconds_to_close(now: datetime) -> float:
    ny = now.astimezone(NY)
    close = ny.replace(hour=16, minute=0, second=0, microsecond=0)
    if ny >= close or ny.weekday() >= 5:
        nxt = ny + timedelta(days=1)
        while nxt.weekday() >= 5:
            nxt += timedelta(days=1)
        close = nxt.replace(hour=16, minute=0, second=0, microsecond=0)
        open_ = nxt.replace(hour=9, minute=30, second=0, microsecond=0)
        return max((close - open_).total_seconds(), 60.0)          # a full session remains
    open_ = ny.replace(hour=9, minute=30, second=0, microsecond=0)
    return max((close - max(ny, open_)).total_seconds(), 60.0)


def flip_probability(price: float, level: float, sigma_ann: float, secs: float, holding: bool) -> float:
    """P(close crosses `level` against the current signal): below if holding, above if out (zero drift)."""
    if not (price > 0 and level > 0 and sigma_ann > 0):
        return float("nan")
    p_below = phi(math.log(level / price) / (sigma_ann * math.sqrt(secs / YEAR_S)))
    return p_below if holding else 1 - p_below


def position_metrics(sym, qty, last, prev_close, avg_cost, sig20, sig_live, state, regime) -> dict:
    sig = max(sig20 or 0.0, sig_live or 0.0) or 0.6
    if sym == "TQQQ":
        mu = MU[("TQQQ", "stagflation")] if regime == "stagflation" else MU[("TQQQ", "up" if state else "down")]
    elif sym == "TMF":
        mu = MU[("TMF", "deflation" if regime == "deflation" else "other")]
    elif sym == "UGL":
        mu = MU[("UGL", "stagflation" if regime == "stagflation" else "other")]
    else:
        mu = 0.0
    value = qty * last
    h = 1 / 252
    var = value * (Z95 * sig * math.sqrt(h) - mu * h)
    es = value * (ES95 * sig * math.sqrt(h) - mu * h)
    exp1d = value * mu * h
    return dict(symbol=sym, qty=qty, last=last, value=value, prev_close=prev_close, avg_cost=avg_cost,
                pnl_today=qty * (last - prev_close) if prev_close else None,
                pnl_today_pct=(last / prev_close - 1) if prev_close else None,
                pnl_vs_avg=qty * (last - avg_cost) if avg_cost else None,
                pnl_vs_avg_pct=(last / avg_cost - 1) if avg_cost else None,
                sigma_live=sig_live, sigma_20d=sig20, mu_ann=mu, exp_1d=exp1d, var95_1d=var, es95_1d=es,
                reward_risk=(exp1d / es) if es > 0 else None)


class Monitor:
    def __init__(self, broker_name: str, strategy_fn, broker=None, clock=time.time, sleeper=time.sleep,
                 poll_s: float = 2.0):
        from ..brokers import live as L
        self.L, self.broker_name, self.strategy_fn = L, broker_name, strategy_fn
        self.br = broker or L.make_broker(broker_name)
        self.clock, self.sleeper, self.poll_s = clock, sleeper, poll_s
        self.vol: dict = {}
        self.seen: dict = {}
        self.daily: dict = {}
        self.pos_t, self.positions, self.avg = 0.0, {}, {}

    # ---------------------------------------------------------------- slow-moving inputs
    def _daily(self, sym):
        today = str(date.today())
        if sym not in self.daily or self.daily[sym]["day"] != today:
            closes = self.br.daily_closes(sym, 210) if hasattr(self.br, "daily_closes") else []
            px = [c for _, c in closes]
            lr = np.diff(np.log(px[-21:])) if len(px) > 21 else np.array([])
            ny_today = datetime.now(NY).date().isoformat()
            hist = [c for d, c in closes if d < ny_today] or px      # completed sessions only
            self.daily[sym] = dict(day=today, prev_close=hist[-1] if hist else None,
                                   ma200=float(np.mean(hist[-200:])) if len(hist) >= 150 else None,
                                   sig20=float(lr.std() * math.sqrt(252)) if len(lr) > 5 else None)
        return self.daily[sym]

    def _positions(self):
        if self.clock() - self.pos_t > 60:
            hold = self.br.holdings() if hasattr(self.br, "holdings") else [
                dict(symbol=t, quantity=q) for t, q in self.br.positions().items()]
            self.positions = {h["symbol"]: float(h["quantity"]) for h in hold if h.get("currency", "USD") == "USD"
                              and float(h["quantity"]) > 0}
            self.avg = {h["symbol"]: float(h.get("averagePurchasePrice") or 0) for h in hold}
            self.pos_t = self.clock()
        return self.positions

    def _ticks(self, sym):
        v = self.vol.setdefault(sym, OnlineVol())
        try:
            prints = self.br.trades(sym, 50) if hasattr(self.br, "trades") else []
        except Exception:
            prints = []
        last_seen = self.seen.get(sym, "")
        new = sorted([p for p in prints if p["time"] > last_seen], key=lambda p: p["time"])
        for p in new:
            v.update(datetime.fromisoformat(p["time"]).timestamp(), p["price"])
        if new:
            self.seen[sym] = new[-1]["time"]
        return v.ann if v.last_t is not None else None

    # ---------------------------------------------------------------- one step
    def step(self) -> dict:
        from ..fees import settings
        cfg = settings()
        strat = self.strategy_fn()
        st = self.L.load_state(self.broker_name, strat)
        armed = st.get("armed") or {}
        excl = set(armed.get("exclude") or [])
        pos = self._positions()
        syms = sorted(set(pos) | {"QQQ"})
        px = self.br.prices(syms)
        regime = self._regime()
        q = self._daily("QQQ")
        holding_tqqq = pos.get("TQQQ", 0) > 0
        qqq_sig = self._ticks("QQQ") or q["sig20"]
        trend_up = bool(q["ma200"] and px.get("QQQ") and px["QQQ"] > q["ma200"])
        rows = []
        for s in sorted(pos):
            dd = self._daily(s)
            live = self._ticks(s)
            rows.append(position_metrics(s, pos[s], px.get(s) or 0.0, dd["prev_close"], self.avg.get(s),
                                         dd["sig20"], live, trend_up, regime))
        secs = seconds_to_close(datetime.now(timezone.utc))
        flip = flip_probability(px.get("QQQ", 0), q["ma200"] or 0, max(qqq_sig or 0.2, 0.05), secs, holding_tqqq)
        out = dict(time=datetime.now(timezone.utc).isoformat(), strategy=strat, regime=regime,
                   qqq=px.get("QQQ"), qqq_ma200=q["ma200"], qqq_sigma=qqq_sig, trend_up=trend_up,
                   flip_prob=flip, flip_note=("probability today's close turns the trend signal "
                                              + ("OFF (sell tomorrow)" if holding_tqqq else "ON (buy tomorrow)")),
                   positions=rows, totals=dict(value=sum(r["value"] for r in rows),
                                               pnl_today=sum(r["pnl_today"] or 0 for r in rows),
                                               var95_1d=sum(r["var95_1d"] for r in rows),
                                               es95_1d=sum(r["es95_1d"] for r in rows)),
                   breaker_pct=float(cfg.get("breaker_pct", 0.0)))
        out["breaker"] = self._breaker(st, armed, rows, excl, float(cfg.get("breaker_pct", 0.0)), strat)
        p = ROOT / "logs" / "intraday_state.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, default=str, indent=1))
        return out

    def _regime(self):
        try:
            from ..paper.lookup import ranking  # noqa: F401  (ensures package import side effects are cheap)
            dec = (ROOT / "paper" / self.strategy_fn() / "decisions.jsonl")
            if dec.exists():
                last = [json.loads(x) for x in dec.read_text().splitlines()[-1:] if x.strip()]
                return (last[0].get("macro_regime") or last[0].get("regime")) if last else None
        except Exception:
            pass
        return None

    def _breaker(self, st, armed, rows, excl, pct, strat):
        if pct <= 0 or not armed or (ROOT / "KILL_SWITCH").exists():
            return None
        today = str(date.today())
        hit = [r for r in rows if r["symbol"] not in excl and r["pnl_today_pct"] is not None
               and r["pnl_today_pct"] <= -pct and st.get("breaker_day", {}).get(r["symbol"]) != today]
        if not hit:
            return None
        allow_ext = armed.get("sessions", "regular") == "extended"
        session, why = self.L.current_session(self.br, allow_ext, edges_ok=True)
        if session is None:
            return dict(waiting=[r["symbol"] for r in hit], why=why)
        from ..brokers.base import Order
        frac = session == "regular" and getattr(self.br, "supports_fractional", False)
        orders = [Order(r["symbol"], -(r["qty"] if frac else math.floor(r["qty"])), r["last"],
                        f"catastrophe breaker: {r['pnl_today_pct']:.1%} vs previous close") for r in hit]
        orders = [o for o in orders if o.qty < 0]
        with self.L._Lock(self.broker_name, wait_s=60):
            st = self.L.load_state(self.broker_name, strat)
            self.L._execute(self.br, orders, st, self.broker_name, strat, self.L._mode(st), session=session)
            bd = st.setdefault("breaker_day", {})
            for r in hit:
                bd[r["symbol"]] = today
            self.L.save_state(self.broker_name, strat, st)
        self.L.log(dict(action="breaker", strategy=strat, orders=[o.__dict__ for o in orders], session=session))
        return dict(sold=[o.ticker for o in orders], session=session)

    def run(self, max_steps: int | None = None):
        n = 0
        while True:
            try:
                self.step()
            except Exception as e:
                (ROOT / "logs").mkdir(parents=True, exist_ok=True)
                (ROOT / "logs" / "intraday_state.json").write_text(json.dumps(dict(
                    time=datetime.now(timezone.utc).isoformat(), error=str(e)[:300])))
                self.sleeper(10)
            n += 1
            if max_steps and n >= max_steps:
                return
            self.sleeper(self.poll_s)
