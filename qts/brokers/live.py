"""Live (real-broker) execution of a paper strategy's decisions.

Two modes (chosen when arming):
  sub   a virtual sub-account with a fixed budget; never touches anything it did not buy itself
  full  manages the whole US-stock side of the account: existing US holdings are adopted and sold if the
        strategy does not want them (except --exclude tickers); every run sizes positions from the LIVE account
        value (USD cash + US holdings), so deposits and withdrawals are absorbed automatically; a cash reserve is
        kept; margin is never used (buys are capped at cash buying power). KRW holdings are never touched.

Commands (python -m qts broker ...):
  status    read-only: broker account, US holdings, sub-account, armed state
  plan      dry run: the orders the next sync would send
  arm       one-time human confirmation (strategy, budget, policy, end date) required for unattended live orders
  disarm    stop all future live orders (positions are kept)
  sync      execute the latest decision (only with --execute, only while armed, only during safe market hours)
  liquidate sell everything the system bought (manual override), then disarm

Safety (all enforced in code): instrument policy, broker metadata + exchange-warning check, price sanity check
(broker price vs last close), regular-session window (15 min after open .. 65 min before close), per-order and
turnover caps, cash cap, idempotent once-per-decision execution, KILL_SWITCH file, full audit log.
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from ..config import ROOT
from .base import Broker, Order
from .execution import ExecConfig, can_smart, smart_execute
from .policy import POLICIES, InstrumentPolicy
from .sync import last_prices, last_regular_close, load_targets

STATE_DIR = ROOT / "broker_state"
LOG_DIR = ROOT / "broker_log"
MIN_ORDER_USD = 5.0
MAINT_MIN_FRAC = 0.0025      # maintenance orders below 0.25% of the account are skipped
MAX_ORDER_FRAC = float(os.environ.get("QTS_MAX_ORDER_FRAC", 0.15))
MAX_TURNOVER = float(os.environ.get("QTS_MAX_TURNOVER", 0.60))
PRICE_TOLERANCE = 0.08
OPEN_BUFFER = timedelta(minutes=15)
CLOSE_BUFFER = timedelta(minutes=65)       # Toss: amount/fractional orders close 1h before the close


TURNOVER_CAPS = {"initial_full": 2.2, "initial_sub": 1.05, "rebalance": 1.25, "maintain": 0.5}


@dataclass
class Armed:
    broker: str
    strategy: str
    budget_usd: float
    policy: str
    until: str
    armed_at: str
    mode: str = "sub"
    reserve_pct: float = 0.02
    exclude: tuple = ()
    max_slippage: float = 0.015
    sessions: str = "regular"          # "regular" or "extended" (also day / pre / after market, whole-share limits)
    guard_drop: float = 0.0            # gap guard: sell down when managed holdings fall this much vs last close
    guard_keep: float = 0.5            # fraction of holdings kept when the guard fires


def _state_path(broker: str, strategy: str) -> Path:
    return STATE_DIR / f"{broker}__{strategy}.json"


def load_state(broker: str, strategy: str) -> dict:
    p = _state_path(broker, strategy)
    return json.loads(p.read_text()) if p.exists() else {"armed": None, "cash": None, "positions": {},
                                                          "last_decision": None, "history": []}


def save_state(broker: str, strategy: str, st: dict):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    _state_path(broker, strategy).write_text(json.dumps(st, indent=1, default=str))


def log(entry: dict):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with (LOG_DIR / f"{date.today()}.jsonl").open("a") as f:
        f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), **entry}, default=str) + "\n")


def make_broker(name: str) -> Broker:
    if name == "toss":
        from .toss import TossBroker
        return TossBroker()
    if name == "alpaca":
        from .alpaca import AlpacaBroker
        return AlpacaBroker(live=False)
    raise ValueError(f"unknown broker '{name}' (available: toss, alpaca)")


# ------------------------------------------------------------------------------ planning
def plan(targets: dict[str, float], managed: dict[str, float], cash: float, prices: dict[str, float],
         policy: InstrumentPolicy, fractional: bool, meta: dict | None = None, warnings: dict | None = None,
         kind: str = "rebalance", band: float = 0.02, surplus_threshold: float = 0.03):
    """Orders moving the managed holdings toward `targets` (weights of managed value + cash).

    kind="rebalance": full move to targets (decision days).
    kind="maintain" : between decisions; exits unwanted names, invests surplus cash (e.g. a deposit) into
                      under-weight targets, raises cash on a deficit (withdrawal / negative cash), and retries
                      targets that are more than `band` below weight (e.g. unfilled orders).
    """
    notes, blocked = [], {}
    nav = cash + sum(q * prices.get(t, 0.0) for t, q in managed.items())
    tg = {}
    for t, w in targets.items():
        ok, why = policy.check_buy(t, (meta or {}).get(t), (warnings or {}).get(t))
        if ok:
            tg[t] = w
        elif t in managed and w > 0 and policy.classify(t) != "unknown" and not why.startswith("exchange warning"):
            tg[t] = min(w, managed[t] * prices.get(t, 0.0) / max(nav, 1))     # may keep, may not add
        elif w > 0:
            blocked[t] = why
    if blocked:
        notes.append("not bought (policy): " + ", ".join(f"{t} [{why}]" for t, why in blocked.items()) +
                     " -> that weight stays in cash")
    rnd = (lambda q: q) if fractional else (lambda q: float(np.floor(q)))
    sells, buys = [], []
    diffs = {}
    for t in sorted(set(tg) | set(managed)):
        p = prices.get(t)
        if p is None or not np.isfinite(p) or p <= 0:
            notes.append(f"{t}: no price, skipped")
            continue
        have = managed.get(t, 0.0)
        if tg.get(t, 0.0) <= 0 and have > 0:
            if have * p >= MIN_ORDER_USD or kind == "rebalance":
                sells.append(Order(t, -have, p, "exit"))
            continue
        diffs[t] = (tg.get(t, 0.0) * nav - have * p, p, have)
    desired_cash = nav * max(0.0, 1 - sum(tg.values()))
    surplus = cash + sum(-o.qty * o.est_price for o in sells) - desired_cash
    if kind == "rebalance":
        for t, (diff, p, have) in diffs.items():
            if diff <= -MIN_ORDER_USD:
                q = rnd(min(have, -diff / p))
                if q > 0:
                    sells.append(Order(t, -q, p, "trim"))
            elif diff >= MIN_ORDER_USD:
                q = rnd(diff / p)
                if q > 0:
                    buys.append(Order(t, q, p, "buy"))
    else:
        min_m = max(MIN_ORDER_USD, MAINT_MIN_FRAC * nav)          # no tiny maintenance orders (commission, churn)
        if surplus < -max(0.01 * nav, 50.0):                     # cash deficit: trim, overweights first
            need = -surplus
            over = {t: -d for t, (d, p, h) in diffs.items() if d < 0}
            pool = over if sum(over.values()) >= need else {t: h * p for t, (d, p, h) in diffs.items() if h > 0}
            tot = sum(pool.values())
            for t, v in pool.items():
                d, p, h = diffs[t]
                q = rnd(min(h, need * v / tot / p)) if tot > 0 else 0
                if q * p >= min_m:
                    sells.append(Order(t, -q, p, "raise cash"))
            notes.append(f"cash deficit ${need:,.2f}: trimming positions")
        invest_all = surplus > max(surplus_threshold * nav, 50.0)
        for t, (diff, p, have) in diffs.items():
            if diff >= min_m and (invest_all or diff >= band * nav):
                q = rnd(diff / p)
                if q > 0:
                    buys.append(Order(t, q, p, "invest cash" if invest_all else "top up"))
        if invest_all:
            notes.append(f"surplus cash ${surplus:,.2f} invested into the current targets")
    proceeds = sum(-o.qty * o.est_price for o in sells)
    need = sum(o.qty * o.est_price for o in buys)
    avail = max(0.0, cash + proceeds - (desired_cash if kind == "maintain" else 0.0))
    if need > avail:
        f = avail * 0.995 / need if need > 0 else 0.0
        buys = [Order(o.ticker, rnd(o.qty * f), o.est_price, o.reason) for o in buys]
        buys = [o for o in buys if o.qty * o.est_price >= MIN_ORDER_USD]
        notes.append(f"buys scaled by {f:.3f} to available cash ${avail:,.2f}")
    return sells, buys, nav, notes


def limits(orders: list[Order], nav: float, cap_kind: str = "rebalance") -> list[str]:
    errs = []
    for o in orders:
        if o.qty > 0 and o.notional > MAX_ORDER_FRAC * nav + 1e-6:
            errs.append(f"{o.ticker}: buy ${o.notional:,.0f} > {MAX_ORDER_FRAC:.0%} of managed value")
    cap = TURNOVER_CAPS.get(cap_kind, MAX_TURNOVER)
    turnover = sum(o.notional for o in orders) / max(nav, 1)
    if turnover > cap:
        errs.append(f"turnover {turnover:.0%} > cap {cap:.0%}")
    return errs


def price_check(prices: dict[str, float], ref: dict[str, float]) -> dict[str, str]:
    bad = {}
    for t, p in prices.items():
        r = ref.get(t)
        if r and np.isfinite(r) and abs(p / r - 1) > PRICE_TOLERANCE:
            bad[t] = f"broker price {p:.2f} vs last close {r:.2f} ({p / r - 1:+.1%})"
    return bad


# ------------------------------------------------------------------------------ commands
def _preview_targets(strategy: str, last_processed: str | None):
    """Targets from the daily preview (qts preview) if it is from the latest processed close."""
    p = ROOT / "previews" / strategy / "latest.csv"
    if not p.exists():
        return None
    import pandas as pd
    df = pd.read_csv(p)
    if df.empty or (last_processed and str(df["as_of_close"].iloc[0]) < str(last_processed)):
        return None                            # older than the latest processed close: stale
    w = {r.ticker: float(r.would_hold_weight) for r in df.itertuples() if r.would_hold_weight > 0}
    return (w, str(df["as_of_close"].iloc[0])) if w else None


def _mode(st) -> str:
    return (st.get("armed") or {}).get("mode") or st.get("mode") or "sub"


def _view(br: Broker, st: dict, budget: float | None, mode: str):
    held = br.positions()
    excl = set((st.get("armed") or {}).get("exclude") or st.get("exclude") or [])
    if mode == "full":
        managed = {t: q for t, q in held.items() if q > 0 and t not in excl}
        cash = br.buying_power_usd() if hasattr(br, "buying_power_usd") else br.account()["cash"]
    else:
        managed = {t: min(q, held.get(t, 0.0)) for t, q in st["positions"].items()}
        for t, q in st["positions"].items():
            if held.get(t, 0.0) + 1e-9 < q:
                print(f"  note: broker shows {held.get(t, 0.0)} {t} < system record {q}; using broker quantity")
        cash = st["cash"] if st["cash"] is not None else float(budget or 0)
    return held, managed, cash, excl


def status(broker_name: str, strategy: str, broker: Broker | None = None):
    br = broker or make_broker(broker_name)
    st = load_state(broker_name, strategy)
    mode = _mode(st)
    acct = br.account()
    pos = br.positions()
    excl = set((st.get("armed") or {}).get("exclude") or [])
    print(f"[{br.name}{' LIVE' if br.live else ' paper'}] US equity ${acct['equity']:,.2f}, USD cash buying power "
          f"${acct['cash']:,.2f}, US positions {len(pos)}  | mode: {mode}")
    if hasattr(br, "commission_rate"):
        try:
            rate = br.commission_rate("US")
            if rate is not None:
                from ..fees import save_settings
                save_settings(commission_rate=rate)
                print(f"  US commission rate on this account: {rate:.3%} per trade (saved for fee-adjusted figures)")
        except Exception as e:
            print(f"  (commission rate not available: {e})")
    for t, q in sorted(pos.items()):
        if mode == "full":
            tag = "   (excluded: never traded)" if t in excl else "   (managed)"
        else:
            m = st["positions"].get(t, 0.0)
            tag = f"   (system-managed {m:.6f})" if m else "   (yours, not managed)"
        print(f"  {t:6s} {q:12.6f}{tag}")
    print(f"armed: {st['armed'] or 'no'}; last executed decision {st['last_decision']}")
    return st


def arm(broker_name: str, strategy: str, budget: float | None, policy: str, until: str, confirm=input,
        mode: str = "sub", reserve_pct: float = 0.02, exclude: list | None = None, max_slippage: float = 0.015,
        broker: Broker | None = None, sessions: str = "regular", guard_drop: float = 0.0, guard_keep: float = 0.5,
        replace_other: bool = False):
    if policy not in POLICIES:
        raise SystemExit(f"unknown policy {policy}; choose from {list(POLICIES)}")
    if mode not in ("sub", "full"):
        raise SystemExit("mode must be 'sub' or 'full'")
    if mode == "sub" and not budget:
        raise SystemExit("sub mode needs --budget USD")
    others = [n for n, a in armed_strategies(broker_name) if n != strategy and (mode == "full" or a.get("mode") == "full")]
    if others and not replace_other:
        raise SystemExit(f"{', '.join(others)} is already armed on {broker_name}; two strategies would fight over the "
                         f"same account. Disarm it first (qts broker disarm --strategy {others[0]}).")
    st = load_state(broker_name, strategy)
    exclude = sorted({t.strip().upper() for t in (exclude or []) if t.strip()})
    print(f"About to ARM live trading:\n  broker   {broker_name} (REAL orders)\n  strategy {strategy}\n  mode     {mode}")
    if mode == "full":
        br = broker or make_broker(broker_name)
        held = {t: q for t, q in br.positions().items() if t not in exclude}
        print(f"  manages the WHOLE US-stock side of the account: {len(held)} current US holdings may be SOLD if the")
        print(f"  strategy does not want them ({', '.join(sorted(held)) or 'none'}); excluded: {', '.join(exclude) or 'none'}")
        print(f"  cash reserve {reserve_pct:.1%}; buys use cash only (no margin); KRW holdings untouched")
        phrase = f"{strategy} FULL"
    else:
        print(f"  budget   ${budget:,.2f} (sub-account; other holdings untouched)")
        phrase = f"{strategy} {int(budget)}"
    print(f"  {POLICIES[policy].summary()}\n  max slippage per order {max_slippage:.1%}\n  until    {until}")
    print(f"  sessions {sessions}" + (" (also day/pre/after market: whole-share limit orders)" if sessions == "extended" else ""))
    if guard_drop > 0:
        print(f"  gap guard: if managed holdings fall {guard_drop:.1%} below the last close, sell down to "
              f"{guard_keep:.0%} (any allowed session); no re-buying until the next weekly decision")
    if confirm(f"Type '{phrase}' to confirm: ").strip() != phrase:
        raise SystemExit("confirmation mismatch; not armed")
    if mode == "sub" and st["cash"] is None:
        st["cash"] = float(budget)
    for o in others:
        disarm(broker_name, o)
    st["armed"] = asdict(Armed(broker_name, strategy, float(budget or 0), policy, until, datetime.now().isoformat(),
                               mode, float(reserve_pct), tuple(exclude), float(max_slippage), sessions,
                               float(guard_drop), float(guard_keep)))
    save_state(broker_name, strategy, st)
    log(dict(action="arm", **st["armed"]))
    print("armed.")


def armed_strategies(broker_name: str) -> list[tuple[str, dict]]:
    """[(strategy, armed settings)] currently armed on a broker."""
    out = []
    for p in sorted(STATE_DIR.glob(f"{broker_name}__*.json")) if STATE_DIR.exists() else []:
        if p.name.endswith("__last_plan.json"):
            continue
        try:
            a = json.loads(p.read_text()).get("armed")
        except Exception:
            continue
        if a:
            out.append((p.stem.split("__", 1)[1], a))
    return out


def set_exclude(broker_name: str, strategy: str, tickers: list[str]) -> list[str]:
    """Change the hold list (never traded) of an armed strategy without re-arming."""
    st = load_state(broker_name, strategy)
    if not st.get("armed"):
        raise SystemExit("not armed")
    new = sorted({t.strip().upper() for t in tickers if t and t.strip()})
    old = list(st["armed"].get("exclude") or [])
    st["armed"]["exclude"] = new
    save_state(broker_name, strategy, st)
    log(dict(action="exclude", broker=broker_name, strategy=strategy, old=old, new=new))
    return new


def disarm(broker_name: str, strategy: str):
    st = load_state(broker_name, strategy)
    st["armed"] = None
    save_state(broker_name, strategy, st)
    log(dict(action="disarm", broker=broker_name, strategy=strategy))
    print("disarmed: no further live orders. Positions are kept.")


EXT_BUFFER = timedelta(minutes=5)


def current_session(br: Broker, allow_extended: bool, edges_ok: bool = False) -> tuple[str | None, str]:
    """Return (session name, reason). Regular: 15 min after open .. 65 min before close.
    Extended (opt-in): Toss day market / pre-market / after-market, 5 min inside each edge."""
    if hasattr(br, "sessions"):
        now = None
        for name, a, b in br.sessions():
            now = now or datetime.now(a.tzinfo)
            if name == "regularMarket" and a + OPEN_BUFFER <= now <= b - CLOSE_BUFFER:
                return "regular", "inside the regular session window"
            if edges_ok and name == "regularMarket" and a <= now <= b - EXT_BUFFER:
                return "regularEdge", "regular session edge (whole-share limit orders only)"
            if allow_extended and name != "regularMarket" and a + EXT_BUFFER <= now <= b - EXT_BUFFER:
                return name, f"inside {name} (extended hours: whole-share limit orders only)"
        return None, ("outside the allowed trading windows" +
                      ("" if allow_extended else " (regular session only; arm with --sessions extended to also use "
                                                 "day/pre/after market)"))
    sess = getattr(br, "regular_session", None)
    if sess is None:
        return "regular", "session check not available for this broker"
    s = sess()
    if s is None:
        return None, "US market closed today"
    now = datetime.now(s[0].tzinfo)
    if now < s[0] + OPEN_BUFFER:
        return None, f"too early: orders allowed from {(s[0] + OPEN_BUFFER):%H:%M} (broker time)"
    if now > s[1] - CLOSE_BUFFER:
        return None, f"too late: orders allowed until {(s[1] - CLOSE_BUFFER):%H:%M} (broker time)"
    return "regular", "inside the regular session window"


def _session_ok(br: Broker, allow_extended: bool = False) -> tuple[bool, str]:
    name, why = current_session(br, allow_extended)
    return name is not None, why


def _record(st, o: Order, filled_q: float, filled_amt: float, mode: str, extra: dict | None = None):
    sgn = 1 if o.qty > 0 else -1
    if mode == "sub":
        st["positions"][o.ticker] = max(0.0, st["positions"].get(o.ticker, 0.0) + sgn * filled_q)
        if st["positions"][o.ticker] <= 1e-9:
            st["positions"].pop(o.ticker)
        st["cash"] = (st["cash"] or 0.0) - sgn * filled_amt - (extra or {}).get("commission", 0.0) \
            - (extra or {}).get("tax", 0.0)                               # fees always reduce cash
    st["history"].append(dict(date=str(date.today()), ticker=o.ticker, side=o.side, qty=filled_q,
                              amount=filled_amt, reason=o.reason, **(extra or {})))


def _execute(br: Broker, orders: list[Order], st: dict, broker_name: str, strategy: str, mode: str = "sub",
             cfg: ExecConfig | None = None, sleeper=None, session: str = "regular"):
    import time as _t
    cfg = cfg or ExecConfig(max_slippage=(st.get("armed") or {}).get("max_slippage", 0.015),
                            allow_fraction=(session == "regular"))
    smart = can_smart(br)
    for o in orders:
        if smart:
            try:
                f = smart_execute(br, o.ticker, o.qty, o.est_price, cfg, sleeper or _t.sleep)
            except Exception as e:
                log(dict(action="error", order=o.__dict__, error=str(e)))
                print(f"  FAILED {o.side} {o.ticker}: {e}")
                continue
            log(dict(action="executed", order=o.__dict__, fill=f.to_dict()))
            _record(st, o, f.filled_qty, f.filled_amount, mode,
                    dict(status=f.status, avg_price=f.avg_price, slippage_bps=f.slippage_bps, notes=f.notes,
                         commission=round(f.commission, 4), tax=round(f.tax, 4)))
            save_state(broker_name, strategy, st)
            slip = f"{f.slippage_bps:+.1f}bp" if f.slippage_bps is not None else "n/a"
            print(f"  {o.side.upper():4s} {o.ticker:6s} {f.filled_qty:.6f}/{abs(o.qty):.6f} ~${f.filled_amount:,.2f} "
                  f"fee ${f.commission + f.tax:,.2f} slippage {slip} [{f.status}] {'; '.join(f.notes)}")
            continue
        try:
            r = br.submit(o)
        except Exception as e:
            log(dict(action="error", order=o.__dict__, error=str(e)))
            print(f"  FAILED {o.side} {o.ticker}: {e}")
            continue
        log(dict(action="submitted", order=o.__dict__, response=r))
        filled_q, filled_amt = abs(o.qty), abs(o.qty) * o.est_price
        _record(st, o, filled_q, filled_amt, mode)
        save_state(broker_name, strategy, st)
        print(f"  {o.side.upper():4s} {o.ticker:6s} qty {filled_q:.6f} ~${filled_amt:,.2f}")


LOCK_STALE_H = 3.0


class _Lock:
    """One trading run per broker account at a time (autopilot vs. a manual command started together)."""
    def __init__(self, broker_name: str, wait_s: float = 0.0):
        self.p = STATE_DIR / f"{broker_name}.lock"
        self.wait_s = wait_s

    def __enter__(self):
        import time as _t
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        deadline = _t.time() + self.wait_s
        while self.p.exists() and _t.time() < deadline:      # e.g. the news stream waiting for a daily sync
            _t.sleep(2)
        if self.p.exists():
            age_h = (datetime.now().timestamp() - self.p.stat().st_mtime) / 3600
            if age_h < LOCK_STALE_H:
                raise SystemExit(f"another QTS run is trading this account right now (started {age_h * 60:.0f} min ago:"
                                 f" {self.p.read_text().strip()}). Nothing sent; try again later.")
            self.p.unlink()                                       # left behind by a crash
        fd = os.open(self.p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f"pid {os.getpid()} at {datetime.now():%Y-%m-%d %H:%M}".encode())
        os.close(fd)
        return self

    def __exit__(self, *exc):
        try:
            self.p.unlink()
        except FileNotFoundError:
            pass


def sync(broker_name: str, strategy: str, execute: bool = False, budget: float | None = None,
         policy: str = "kr_retail_basic", broker: Broker | None = None, now_ok=None, sleeper=None,
         force: bool = False) -> dict:
    """Plan (dry run) or execute. Safe to call repeatedly: a weekly decision is executed once, maintenance
    trades at most once a day (unless force), and two runs never trade the same account at the same time."""
    if not execute:
        return _sync(broker_name, strategy, False, budget, policy, broker, now_ok, sleeper, force)
    with _Lock(broker_name):
        return _sync(broker_name, strategy, True, budget, policy, broker, now_ok, sleeper, force)


def _sync(broker_name, strategy, execute, budget, policy, broker, now_ok, sleeper, force) -> dict:
    st = load_state(broker_name, strategy)
    armed = st.get("armed")
    mode = _mode(st)
    pol = POLICIES[(armed or {}).get("policy", policy)]
    reserve = float((armed or {}).get("reserve_pct", 0.02)) if mode == "full" else 0.0
    tg = load_targets(strategy)
    new = bool(tg["targets"]) and tg["decided"] == tg["last_processed"] and st.get("last_decision") != tg["decided"]
    preview = _preview_targets(strategy, tg.get("last_processed"))
    if new:
        kind, targets_raw, decided = "rebalance", dict(tg["targets"]), tg["decided"]
    elif st.get("last_targets"):
        kind, targets_raw, decided = "maintain", dict(st["last_targets"]), st.get("last_decision")
        if execute and not force and st.get("last_maintain") == str(date.today()):
            print(f"[{strategy}] no new weekly decision, and today's maintenance already ran: nothing to do. "
                  f"(Use --force after a deposit/withdrawal to act again today; `qts broker plan` only shows.)")
            return {"orders": [], "skipped": "maintenance already ran today"}
    elif preview:                               # first start between weekly decisions: use today's preview
        kind, targets_raw, decided = "rebalance", dict(preview[0]), f"preview {preview[1]}"
        tg = dict(tg, targets=preview[0], decided=decided)
        new = True
    elif tg["targets"]:                         # first start, no fresh preview: latest weekly decision
        kind, targets_raw, decided = "rebalance", dict(tg["targets"]), tg["decided"]
        new = True
    else:
        print(f"[{strategy}] no decision or preview to execute yet (run the paper step / preview first).")
        return {"orders": []}
    br = broker or make_broker(broker_name)
    held, managed, cash, excl = _view(br, st, budget, mode)
    if mode == "sub" and cash <= 0 and not managed:
        others = [n for n, _ in armed_strategies(broker_name) if n != strategy]
        raise SystemExit(f"{strategy} is not armed on {broker_name}"
                         + (f" (armed: {', '.join(others)}; add --strategy {others[0]})" if others else
                            " and nothing else is. Arm first: in the dashboard (My real account -> Controls -> Arm), "
                            "or: python -m qts broker arm --mode full --strategy v7_adaptive_fee --until 2027-05-07"))
    if new:
        st["news_overrides"] = {}               # a new weekly decision replaces news-driven changes
    for t, o in (st.get("news_overrides") or {}).items():
        targets_raw[t] = float(o["target"]) / (1 - reserve) if reserve < 1 else 0.0   # keep news trades
    targets_raw = {t: w * (1 - reserve) for t, w in targets_raw.items() if t not in excl}
    syms = sorted(set(targets_raw) | set(managed))
    ref = last_prices(syms)
    bp = getattr(br, "prices", None)
    px = bp(syms) if bp else dict(ref)
    for t in syms:
        if px.get(t) is None:
            px[t] = ref.get(t)
    bad = price_check({t: p for t, p in px.items() if p}, ref)
    buy_syms = [t for t, w in targets_raw.items() if w > 0]
    meta = br.instrument_meta(buy_syms) if hasattr(br, "instrument_meta") and buy_syms else {}
    warns = {t: br.warnings(t) for t in buy_syms if t not in managed} if hasattr(br, "warnings") else {}
    nav0 = cash + sum(q * (px.get(t) or 0.0) for t, q in managed.items())
    targets = {}
    for t, w in targets_raw.items():           # suspicious price: never buy; if held keep current weight
        if t in bad and w > 0:
            w = (managed.get(t, 0.0) * (px.get(t) or 0.0) / nav0) if (t in managed and nav0 > 0) else 0.0
        targets[t] = w
    allow_ext = (armed or {}).get("sessions", "regular") == "extended"
    if now_ok:
        ok_s, why_s = now_ok()
        session = "regular" if ok_s else None
    else:
        session, why_s = current_session(br, allow_ext)
    fractional = getattr(br, "supports_fractional", False) and session in ("regular", None)
    guard = st.get("guard") or {}
    if guard.get("active") and kind == "maintain":
        kind = "guarded"                       # gap guard fired: no re-buying until the next weekly decision
    sells, buys, nav, notes = plan(targets, managed, cash, px, pol, fractional, meta, warns,
                                   kind="maintain" if kind == "guarded" else kind)
    if kind == "guarded":
        buys = []
        notes.append("gap guard active: no buys until the next weekly decision")
    tripped = {t for t, d in (st.get("breaker_day") or {}).items() if d == str(date.today())}
    if tripped:
        buys = [o for o in buys if o.ticker not in tripped]
        notes.append(f"catastrophe breaker today: no re-buying {', '.join(sorted(tripped))} until tomorrow")
    notes += [f"{t}: skipped ({why})" for t, why in bad.items()]
    first = mode == "full" and not st.get("adopted")
    cap_kind = ("initial_full" if first else "initial_sub" if (mode == "sub" and not managed) else kind)
    errs = limits(sells + buys, nav, cap_kind)
    acct_cash = cash if mode == "full" else br.account().get("cash", 0.0)
    if sum(o.notional for o in buys) > acct_cash + sum(o.notional for o in sells) + 1:
        errs.append(f"buys exceed the USD cash buying power (${acct_cash:,.2f}); no margin is used. "
                    f"Convert KRW to USD in the app")
    label = "whole US account" if mode == "full" else "sub-account"
    print(f"[{strategy} -> {br.name}{' LIVE' if br.live else ' paper'}] {kind} for decision {decided}, "
          f"{label} ${nav:,.2f} (cash ${cash:,.2f}; {pol.name})")
    for o in sells + buys:
        print(f"  {o.side.upper():4s} {o.ticker:6s} {abs(o.qty):12.6f} ~${o.notional:,.2f}  [{o.reason}]")
    if not sells and not buys:
        print("  nothing to trade")
    for n in notes + errs:
        print("  ! " + n)
    plan_rec = dict(strategy=strategy, broker=br.name, decided=decided, kind=kind, mode=mode, nav=nav, cash=cash,
                    notes=notes, errors=errs, orders=[o.__dict__ for o in sells + buys], policy=pol.name,
                    execute=execute, sent=False, at=datetime.now().isoformat())
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    (STATE_DIR / f"{broker_name}__{strategy}__last_plan.json").write_text(json.dumps(plan_rec, indent=1, default=str))
    log(dict(action="plan", **plan_rec))
    if not execute:
        print("dry run: nothing sent (add --execute; live brokers also need `arm`)")
        return plan_rec
    if (ROOT / "KILL_SWITCH").exists():
        raise SystemExit("KILL_SWITCH present: nothing sent")
    if br.live:
        if not armed:
            raise SystemExit("not armed: run `qts broker arm` first (one-time confirmation)")
        if date.today() > date.fromisoformat(armed["until"]):
            raise SystemExit(f"armed period ended {armed['until']}: nothing sent")
    if not sells and not buys:
        if new:
            st["last_targets"], st["last_decision"] = tg["targets"], tg["decided"]
            st["adopted"] = st.get("adopted") or mode == "full"
            st["guard"] = {}
        if kind in ("maintain", "guarded"):
            st["last_maintain"] = str(date.today())
        save_state(broker_name, strategy, st)
        return plan_rec
    if session is None:
        raise SystemExit(f"not sending: {why_s}")
    if errs:
        raise SystemExit("safety limits violated; nothing sent")
    if mode == "sub" and st["cash"] is None:
        st["cash"] = cash
    if new:
        st["guard"] = {}                       # a new weekly decision ends any gap-guard period
    _execute(br, sells, st, broker_name, strategy, mode, sleeper=sleeper, session=session)
    if mode == "full" and buys:                 # re-read cash after sells settle into buying power
        fresh = br.buying_power_usd() if hasattr(br, "buying_power_usd") else br.account()["cash"]
        need = sum(o.notional for o in buys)
        if need > fresh * 0.995 and need > 0:
            f = max(0.0, fresh * 0.995) / need
            fr = getattr(br, "supports_fractional", False)
            buys = [Order(o.ticker, o.qty * f if fr else float(np.floor(o.qty * f)), o.est_price, o.reason) for o in buys]
            buys = [o for o in buys if o.notional >= MIN_ORDER_USD]
            print(f"  buys scaled by {f:.3f} to fresh cash ${fresh:,.2f}")
    _execute(br, buys, st, broker_name, strategy, mode, sleeper=sleeper, session=session)
    plan_rec["sent"] = True
    plan_rec["session"] = session
    (STATE_DIR / f"{broker_name}__{strategy}__last_plan.json").write_text(json.dumps(plan_rec, indent=1, default=str))
    if new:
        st["last_targets"], st["last_decision"] = tg["targets"], tg["decided"]
    if kind in ("maintain", "guarded"):
        st["last_maintain"] = str(date.today())
    st["adopted"] = st.get("adopted") or mode == "full"
    save_state(broker_name, strategy, st)
    log(dict(action="synced", strategy=strategy, decided=decided, kind=kind))
    return plan_rec


def liquidate(broker_name: str, strategy: str, confirm=input, broker: Broker | None = None, now_ok=None, sleeper=None):
    with _Lock(broker_name):
        return _liquidate(broker_name, strategy, confirm, broker, now_ok, sleeper)


def _liquidate(broker_name, strategy, confirm, broker, now_ok, sleeper):
    st = load_state(broker_name, strategy)
    mode = _mode(st)
    br = broker or make_broker(broker_name)
    held, managed, cash, excl = _view(br, st, None, mode)
    if not managed:
        print("nothing to sell.")
        return
    print("Will SELL " + ("ALL US holdings (except excluded)" if mode == "full" else "everything the system bought") + ":")
    for t, q in managed.items():
        print(f"  SELL {t} {q:.6f}")
    if confirm("Type 'SELL ALL' to confirm: ").strip() != "SELL ALL":
        raise SystemExit("not confirmed")
    allow_ext = (st.get("armed") or {}).get("sessions", "regular") == "extended"
    session, why = (("regular", "t") if now_ok and now_ok()[0] else (None, now_ok()[1])) if now_ok \
        else current_session(br, allow_ext)
    if session is None:
        raise SystemExit(f"not sending: {why}")
    px = getattr(br, "prices", lambda s: {})(list(managed))
    orders = [Order(t, -q, px.get(t, 0.0), "manual liquidation") for t, q in managed.items()]
    if session != "regular":
        orders = [Order(o.ticker, -float(np.floor(-o.qty)), o.est_price, o.reason) for o in orders]
        orders = [o for o in orders if o.qty < 0]
    _execute(br, orders, st, broker_name, strategy, mode, sleeper=sleeper, session=session)
    st["armed"] = None
    save_state(broker_name, strategy, st)
    log(dict(action="liquidated", strategy=strategy))
    print("liquidated and disarmed.")


def guard(broker_name: str, strategy: str, broker: Broker | None = None, now_ok=None, sleeper=None) -> dict:
    """Gap guard (opt-in): checks managed holdings at live prices against the last regular close and sells
    down to `guard_keep` if they fell more than `guard_drop`. Fires at most once per day; afterwards no re-buying
    until the next weekly decision."""
    st = load_state(broker_name, strategy)
    armed = st.get("armed") or {}
    if not armed or float(armed.get("guard_drop", 0)) <= 0:
        return {"fired": False, "why": "guard off"}
    if (ROOT / "KILL_SWITCH").exists():
        return {"fired": False, "why": "kill switch"}
    today = str(date.today())
    if (st.get("guard") or {}).get("date") == today:
        return {"fired": False, "why": "already fired today"}
    br = broker or make_broker(broker_name)
    mode = _mode(st)
    held, managed, cash, excl = _view(br, st, None, mode)
    if not managed:
        return {"fired": False, "why": "no holdings"}
    ref = last_regular_close(sorted(managed))
    px = br.prices(sorted(managed)) if hasattr(br, "prices") else ref
    v_ref = sum(q * (ref.get(t) or 0) for t, q in managed.items())
    v_now = sum(q * (px.get(t) or ref.get(t) or 0) for t, q in managed.items())
    drop = 1 - v_now / v_ref if v_ref > 0 else 0.0
    rec = {"fired": False, "drop": drop, "threshold": armed["guard_drop"]}
    if drop < float(armed["guard_drop"]):
        return rec
    allow_ext = armed.get("sessions", "regular") == "extended"
    if now_ok:
        ok_s, why = now_ok()
        session = "regular" if ok_s else None
    else:
        session, why = current_session(br, allow_ext)
    if session is None:
        log(dict(action="guard_wait", strategy=strategy, drop=drop, why=why))
        return dict(rec, why=f"drop {drop:.1%} but no tradable session now ({why})")
    try:
        lock = _Lock(broker_name).__enter__()
    except SystemExit as e:
        return dict(rec, why=str(e))
    try:
        return _guard_sell(br, st, armed, managed, px, ref, drop, session, broker_name, strategy, mode, sleeper, rec)
    finally:
        lock.__exit__()


def _guard_sell(br, st, armed, managed, px, ref, drop, session, broker_name, strategy, mode, sleeper, rec):
    today = str(date.today())
    keep = float(armed.get("guard_keep", 0.5))
    rnd = (lambda q: q) if session == "regular" else (lambda q: float(np.floor(q)))
    orders = [Order(t, -rnd(q * (1 - keep)), px.get(t) or ref.get(t), "gap guard") for t, q in managed.items()]
    orders = [o for o in orders if o.qty < 0 and o.notional >= MIN_ORDER_USD]
    print(f"[{strategy}] GAP GUARD: holdings {drop:.1%} below the last close; selling down to {keep:.0%} ({session})")
    _execute(br, orders, st, broker_name, strategy, mode, sleeper=sleeper, session=session)
    st["guard"] = {"active": True, "date": today, "drop": drop}
    save_state(broker_name, strategy, st)
    log(dict(action="guard_fired", strategy=strategy, drop=drop, session=session, orders=[o.__dict__ for o in orders]))
    return dict(rec, fired=True, session=session)


def snapshot(broker_name: str, strategy: str, broker: Broker | None = None) -> dict:
    """Read-only view of the REAL account for the dashboard: US holdings with cost / P&L, cash, and what the
    system intends for each (target weight, keep / trim / sell / buy / excluded)."""
    br = broker or make_broker(broker_name)
    st = load_state(broker_name, strategy)
    armed = st.get("armed") or {}
    mode = _mode(st)
    excl = set(armed.get("exclude") or [])
    items = [h for h in (br.holdings() if hasattr(br, "holdings") else
                         [{"symbol": t, "quantity": q, "currency": "USD"} for t, q in br.positions().items()])
             if h.get("currency") == "USD"]
    cash = br.buying_power_usd() if hasattr(br, "buying_power_usd") else br.account()["cash"]
    tg = load_targets(strategy)
    targets, src = st.get("last_targets"), f"last executed decision {st.get('last_decision')}"
    if not targets:
        pv = _preview_targets(strategy, tg.get("last_processed"))
        targets, src = (pv[0], f"daily preview {pv[1]}") if pv else (tg["targets"], f"weekly decision {tg['decided']}")
    targets = targets or {}
    reserve = float(armed.get("reserve_pct", 0.02)) if mode == "full" else 0.0
    need = [h["symbol"] for h in items if not h.get("lastPrice")]
    live_px = br.prices(need) if need and hasattr(br, "prices") else {}
    rows = []
    for h in items:
        q, last = float(h["quantity"]), float(h.get("lastPrice") or live_px.get(h["symbol"]) or 0)
        avg = float(h.get("averagePurchasePrice") or 0)
        pl = h.get("profitLoss") if isinstance(h.get("profitLoss"), dict) else {}
        pnl_ac = float(pl["amountAfterCost"]) if pl.get("amountAfterCost") not in (None, "") else None
        rate_ac = float(pl["rateAfterCost"]) if pl.get("rateAfterCost") not in (None, "") else None
        rows.append(dict(symbol=h["symbol"], name=h.get("name", ""), quantity=q, avg_price=avg, last_price=last,
                         value=q * last, pnl=(last - avg) * q if avg else None,
                         pnl_pct=(last / avg - 1) if avg else None,
                         pnl_after_fees=pnl_ac, pnl_after_fees_pct=rate_ac))
    nav = sum(r["value"] for r in rows) + cash
    held = {r["symbol"] for r in rows}
    for t in sorted(set(targets) - held - excl):
        if targets[t] > 0:
            rows.append(dict(symbol=t, name="", quantity=0.0, avg_price=None, last_price=None, value=0.0,
                             pnl=None, pnl_pct=None))
    for r in rows:
        w = r["value"] / nav if nav else 0.0
        tw = 0.0 if r["symbol"] in excl else float(targets.get(r["symbol"], 0.0)) * (1 - reserve)
        r["weight"], r["target_weight"] = w, tw
        if not armed:
            r["plan"] = "not armed"
        elif r["symbol"] in excl:
            r["plan"] = "excluded (never traded)"
        elif mode != "full" and r["symbol"] not in st.get("positions", {}):
            r["plan"] = "yours (sub mode: not managed)"
        elif tw == 0:
            r["plan"] = "SELL (not a target)"
        elif w < tw - 0.02:
            r["plan"] = "buy more"
        elif w > tw + 0.02:
            r["plan"] = "trim"
        else:
            r["plan"] = "keep"
    try:
        allow_ext = armed.get("sessions", "regular") == "extended"
        sess, why = current_session(br, allow_ext)
    except Exception as e:
        sess, why = None, f"session check failed: {e}"
    fees_paid = sum(float(x.get("commission") or 0) + float(x.get("tax") or 0) for x in st.get("history", []))
    return dict(rows=rows, cash=cash, nav=nav, mode=mode, armed=bool(armed), fees_paid=fees_paid, armed_cfg=armed, target_source=src,
                session=sess, session_why=why, guard=st.get("guard") or {}, time=datetime.now().isoformat())
