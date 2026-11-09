"""Live (real-broker) execution of a paper strategy's decisions, with a managed sub-account.

The system trades only a *virtual sub-account*: it starts with the budget you arm it with, sizes every
position from that sub-account's own value, and never buys or sells anything it did not buy itself.
Your other holdings are left alone, so there is no need to liquidate anything.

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
from .policy import POLICIES, InstrumentPolicy
from .sync import last_prices, load_targets

STATE_DIR = ROOT / "broker_state"
LOG_DIR = ROOT / "broker_log"
MIN_ORDER_USD = 5.0
MAX_ORDER_FRAC = float(os.environ.get("QTS_MAX_ORDER_FRAC", 0.15))
MAX_TURNOVER = float(os.environ.get("QTS_MAX_TURNOVER", 0.60))
PRICE_TOLERANCE = 0.08
OPEN_BUFFER = timedelta(minutes=15)
CLOSE_BUFFER = timedelta(minutes=65)       # Toss: amount/fractional orders close 1h before the close


@dataclass
class Armed:
    broker: str
    strategy: str
    budget_usd: float
    policy: str
    until: str
    armed_at: str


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
         policy: InstrumentPolicy, fractional: bool, meta: dict | None = None, warnings: dict | None = None):
    """Orders moving the managed sub-account to `targets` (weights of the sub-account's value)."""
    notes, blocked = [], {}
    nav = cash + sum(q * prices.get(t, 0.0) for t, q in managed.items())
    tg = {}
    for t, w in targets.items():
        ok, why = policy.check_buy(t, (meta or {}).get(t), (warnings or {}).get(t))
        if ok:
            tg[t] = w
        elif w > 0:
            blocked[t] = why
    if blocked:
        notes.append("not bought (policy): " + ", ".join(f"{t} [{why}]" for t, why in blocked.items()) +
                     " -> that weight stays in cash")
    sells, buys = [], []
    for t in sorted(set(tg) | set(managed)):
        p = prices.get(t)
        if p is None or not np.isfinite(p) or p <= 0:
            notes.append(f"{t}: no price, skipped")
            continue
        have = managed.get(t, 0.0)
        want_val = tg.get(t, 0.0) * nav
        diff = want_val - have * p
        if tg.get(t, 0.0) <= 0 and have > 0:
            sells.append(Order(t, -have, p, "exit"))
        elif diff <= -MIN_ORDER_USD:
            q = min(have, -diff / p)
            q = q if fractional else float(np.floor(q))
            if q > 0:
                sells.append(Order(t, -q, p, "trim"))
        elif diff >= MIN_ORDER_USD:
            q = diff / p if fractional else float(np.floor(diff / p))
            if q > 0:
                buys.append(Order(t, q, p, "buy"))
    proceeds = sum(-o.qty * o.est_price for o in sells)
    need = sum(o.qty * o.est_price for o in buys)
    avail = cash + proceeds
    if need > avail > 0:
        f = avail * 0.995 / need
        buys = [Order(o.ticker, o.qty * f if fractional else float(np.floor(o.qty * f)), o.est_price, o.reason)
                for o in buys]
        buys = [o for o in buys if o.qty * o.est_price >= MIN_ORDER_USD]
        notes.append(f"buys scaled by {f:.3f} to available cash ${avail:,.2f}")
    return sells, buys, nav, notes


def limits(orders: list[Order], nav: float, initial: bool) -> list[str]:
    errs = []
    for o in orders:
        if o.qty > 0 and o.notional > MAX_ORDER_FRAC * nav + 1e-6:
            errs.append(f"{o.ticker}: buy ${o.notional:,.0f} > {MAX_ORDER_FRAC:.0%} of sub-account")
    cap = 1.05 if initial else max(MAX_TURNOVER, 1.10 if any(o.reason == "exit" for o in orders) else MAX_TURNOVER)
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
def status(broker_name: str, strategy: str, broker: Broker | None = None):
    br = broker or make_broker(broker_name)
    st = load_state(broker_name, strategy)
    acct = br.account()
    pos = br.positions()
    print(f"[{br.name}{' LIVE' if br.live else ' paper'}] US equity ${acct['equity']:,.2f}, USD buying power "
          f"${acct['cash']:,.2f}, US positions {len(pos)}")
    for t, q in sorted(pos.items()):
        m = st["positions"].get(t, 0.0)
        print(f"  {t:6s} {q:12.6f}" + (f"   (system-managed {m:.6f})" if m else "   (yours, not managed)"))
    print(f"armed: {st['armed'] or 'no'}; sub-account cash ${st['cash'] or 0:,.2f}; last executed decision "
          f"{st['last_decision']}")
    return st


def arm(broker_name: str, strategy: str, budget: float, policy: str, until: str, confirm=input):
    if policy not in POLICIES:
        raise SystemExit(f"unknown policy {policy}; choose from {list(POLICIES)}")
    st = load_state(broker_name, strategy)
    print(f"About to ARM live trading:\n  broker   {broker_name} (REAL orders)\n  strategy {strategy}\n"
          f"  budget   ${budget:,.2f} (sub-account; other holdings untouched)\n  {POLICIES[policy].summary()}\n"
          f"  until    {until}")
    if confirm(f"Type '{strategy} {int(budget)}' to confirm: ").strip() != f"{strategy} {int(budget)}":
        raise SystemExit("confirmation mismatch; not armed")
    if st["cash"] is None:
        st["cash"] = float(budget)
    st["armed"] = asdict(Armed(broker_name, strategy, float(budget), policy, until, datetime.now().isoformat()))
    save_state(broker_name, strategy, st)
    log(dict(action="arm", **st["armed"]))
    print("armed.")


def disarm(broker_name: str, strategy: str):
    st = load_state(broker_name, strategy)
    st["armed"] = None
    save_state(broker_name, strategy, st)
    log(dict(action="disarm", broker=broker_name, strategy=strategy))
    print("disarmed: no further live orders. Positions are kept (use `liquidate` to sell them).")


def _session_ok(br: Broker) -> tuple[bool, str]:
    sess = getattr(br, "regular_session", None)
    if sess is None:
        return True, "session check not available for this broker"
    s = sess()
    if s is None:
        return False, "US market closed today"
    now = datetime.now(s[0].tzinfo)
    if now < s[0] + OPEN_BUFFER:
        return False, f"too early: orders allowed from {(s[0] + OPEN_BUFFER):%H:%M} (broker time)"
    if now > s[1] - CLOSE_BUFFER:
        return False, f"too late: orders allowed until {(s[1] - CLOSE_BUFFER):%H:%M} (broker time)"
    return True, "inside the regular session window"


def _execute(br: Broker, orders: list[Order], st: dict, broker_name: str, strategy: str, poll_s: int = 60):
    for o in orders:
        try:
            r = br.submit(o)
        except Exception as e:
            log(dict(action="error", order=o.__dict__, error=str(e)))
            print(f"  FAILED {o.side} {o.ticker}: {e}")
            continue
        log(dict(action="submitted", order=o.__dict__, response=r))
        filled_q, filled_amt = None, None
        oid = r.get("orderId") or r.get("id")
        getter = getattr(br, "order", None)
        for _ in range(poll_s // 5 if getter and oid else 0):
            d = getter(oid) or {}
            ex = d.get("execution") or {}
            if d.get("status") in ("FILLED", "CANCELED", "REJECTED", "REPLACED"):
                filled_q = float(ex.get("filledQuantity") or 0)
                filled_amt = float(ex.get("filledAmount") or 0)
                break
            import time
            time.sleep(5)
        if filled_q is None:              # unknown yet: assume intended; reconciled against holdings next run
            filled_q, filled_amt = abs(o.qty), abs(o.qty) * o.est_price
        sgn = 1 if o.qty > 0 else -1
        st["positions"][o.ticker] = max(0.0, st["positions"].get(o.ticker, 0.0) + sgn * filled_q)
        if st["positions"][o.ticker] <= 1e-9:
            st["positions"].pop(o.ticker)
        st["cash"] = st["cash"] - sgn * filled_amt
        st["history"].append(dict(date=str(date.today()), ticker=o.ticker, side=o.side, qty=filled_q,
                                  amount=filled_amt, reason=o.reason))
        save_state(broker_name, strategy, st)
        print(f"  {o.side.upper():4s} {o.ticker:6s} qty {filled_q:.6f} ~${filled_amt:,.2f}")


def sync(broker_name: str, strategy: str, execute: bool = False, budget: float | None = None,
         policy: str = "kr_retail_basic", broker: Broker | None = None, now_ok=None) -> dict:
    st = load_state(broker_name, strategy)
    armed = st.get("armed")
    pol = POLICIES[(armed or {}).get("policy", policy)]
    tg = load_targets(strategy)
    if not tg["targets"]:
        print(f"[{strategy}] no pending decision (rebalances weekly): nothing to do.")
        return {"orders": []}
    if tg["decided"] != tg["last_processed"]:
        raise SystemExit(f"stale decision ({tg['decided']} vs last close {tg['last_processed']}): run the paper step first")
    if st.get("last_decision") == tg["decided"]:
        print(f"[{strategy}] decision of {tg['decided']} already executed.")
        return {"orders": []}
    br = broker or make_broker(broker_name)
    held = br.positions()
    managed = {t: min(q, held.get(t, 0.0)) for t, q in st["positions"].items()}
    for t, q in st["positions"].items():
        if held.get(t, 0.0) + 1e-9 < q:
            print(f"  note: broker shows {held.get(t, 0.0)} {t} < system record {q}; using broker quantity")
    cash = st["cash"] if st["cash"] is not None else float(budget or 0)
    if cash <= 0 and not managed:
        raise SystemExit("no budget: arm first (qts broker arm ... --budget USD) or pass --budget for a dry run")
    syms = sorted(set(tg["targets"]) | set(managed))
    ref = last_prices(syms)
    bp = getattr(br, "prices", None)
    px = bp(syms) if bp else dict(ref)
    for t in syms:
        px.setdefault(t, ref.get(t))
    bad = price_check({t: p for t, p in px.items() if p}, ref)
    buy_syms = [t for t, w in tg["targets"].items() if w > 0 and t not in managed]
    meta = br.instrument_meta(buy_syms) if hasattr(br, "instrument_meta") and buy_syms else {}
    warns = {t: br.warnings(t) for t in buy_syms} if hasattr(br, "warnings") else {}
    # suspicious price: never BUY it; if already held keep the current weight (no trade); exits still go through
    nav0 = cash + sum(q * (px.get(t) or 0.0) for t, q in managed.items())
    targets = {}
    for t, w in tg["targets"].items():
        if t in bad and w > 0:
            w = (managed.get(t, 0.0) * (px.get(t) or 0.0) / nav0) if (t in managed and nav0 > 0) else 0.0
        targets[t] = w
    sells, buys, nav, notes = plan(targets, managed, cash, px, pol, getattr(br, "supports_fractional", False), meta, warns)
    notes += [f"{t}: skipped ({why})" for t, why in bad.items()]
    initial = not managed
    errs = limits(sells + buys, nav, initial)
    acct_cash = br.account().get("cash", 0.0)
    if sum(o.notional for o in buys) > acct_cash + sum(o.notional for o in sells) + 1:
        errs.append(f"buys exceed the broker's USD buying power (${acct_cash:,.2f}); convert KRW to USD first")
    print(f"[{strategy} -> {br.name}{' LIVE' if br.live else ' paper'}] decision {tg['decided']} ({tg['reason']}), "
          f"sub-account ${nav:,.2f} ({pol.name})")
    for o in sells + buys:
        print(f"  {o.side.upper():4s} {o.ticker:6s} {abs(o.qty):12.6f} ~${o.notional:,.2f}  [{o.reason}]")
    for n in notes + errs:
        print("  ! " + n)
    plan_rec = dict(strategy=strategy, broker=br.name, decided=tg["decided"], nav=nav, notes=notes, errors=errs,
                    orders=[o.__dict__ for o in sells + buys], policy=pol.name, execute=execute, sent=False,
                    at=datetime.now().isoformat())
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
    ok, why = (now_ok() if now_ok else _session_ok(br))
    if not ok:
        raise SystemExit(f"not sending: {why}")
    if errs:
        raise SystemExit("safety limits violated; nothing sent")
    if st["cash"] is None:
        st["cash"] = cash
    _execute(br, sells, st, broker_name, strategy)
    _execute(br, buys, st, broker_name, strategy)
    plan_rec["sent"] = True
    (STATE_DIR / f"{broker_name}__{strategy}__last_plan.json").write_text(json.dumps(plan_rec, indent=1, default=str))
    st["last_decision"] = tg["decided"]
    save_state(broker_name, strategy, st)
    log(dict(action="synced", strategy=strategy, decided=tg["decided"]))
    return plan_rec


def liquidate(broker_name: str, strategy: str, confirm=input, broker: Broker | None = None, now_ok=None):
    st = load_state(broker_name, strategy)
    if not st["positions"]:
        print("nothing to sell: the system holds no positions.")
        return
    br = broker or make_broker(broker_name)
    held = br.positions()
    orders = [Order(t, -min(q, held.get(t, 0.0)), 0.0, "manual liquidation") for t, q in st["positions"].items()
              if min(q, held.get(t, 0.0)) > 0]
    print("Will SELL everything the system bought:")
    for o in orders:
        print(f"  SELL {o.ticker} {abs(o.qty):.6f}")
    if confirm("Type 'SELL ALL' to confirm: ").strip() != "SELL ALL":
        raise SystemExit("not confirmed")
    ok, why = (now_ok() if now_ok else _session_ok(br))
    if not ok:
        raise SystemExit(f"not sending: {why}")
    px = getattr(br, "prices", lambda s: {})(list(st["positions"]))
    orders = [Order(o.ticker, o.qty, px.get(o.ticker, 0.0), o.reason) for o in orders]
    _execute(br, orders, st, broker_name, strategy)
    st["armed"] = None
    save_state(broker_name, strategy, st)
    log(dict(action="liquidated", strategy=strategy))
    print("liquidated and disarmed.")
