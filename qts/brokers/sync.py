"""Mirror a strategy's paper-account targets into a broker account.

Safety model (all must pass before an order is sent):
  * dry run unless --execute
  * live trading needs --live AND env QTS_ALLOW_LIVE=1 AND typing the strategy name to confirm
  * kill switch: if a file named KILL_SWITCH exists in the data folder, nothing is sent
  * the strategy's decision must be fresh (made at the latest close)
  * per-order cap (default 15% of equity) and per-sync turnover cap (default 60%, 110% on regime escalation)
  * whole shares only; market-on-open orders (time_in_force=opg) to match the paper simulation
Every plan and every broker response is appended to broker_log/<date>.jsonl.
"""
from __future__ import annotations

import json
import math
import os
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from ..config import PAPER_DIR, ROOT
from .base import Broker, Order

MAX_ORDER_FRAC = float(os.environ.get("QTS_MAX_ORDER_FRAC", 0.15))
MAX_TURNOVER = float(os.environ.get("QTS_MAX_TURNOVER", 0.60))
MAX_TURNOVER_ESCALATION = 1.10
LOG_DIR = ROOT / "broker_log"


def load_targets(strategy: str, paper_dir: Path = PAPER_DIR) -> dict:
    st = json.loads((paper_dir / strategy / "state.json").read_text())
    pend = st["engine"].get("pending")
    return dict(targets=(pend or {}).get("targets"), decided=(pend or {}).get("decided"),
                reason=(pend or {}).get("reason", ""), last_processed=st["meta"].get("last_processed"))


def last_prices(tickers) -> dict[str, float]:
    import yfinance as yf
    df = yf.download(list(tickers), period="5d", auto_adjust=False, progress=False)["Close"]
    if isinstance(df, pd.Series):
        df = df.to_frame(list(tickers)[0])
    return df.ffill().iloc[-1].to_dict()


def last_regular_close(tickers, now=None) -> dict[str, float]:
    """Last completed regular-session close (drops today's partial bar before 16:00 New York)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    import yfinance as yf
    now = now or datetime.now(ZoneInfo("America/New_York"))
    df = yf.download(list(tickers), period="7d", auto_adjust=False, progress=False)["Close"]
    if isinstance(df, pd.Series):
        df = df.to_frame(list(tickers)[0])
    df = df.ffill()
    if len(df) and df.index[-1].date() >= now.date() and now.hour < 16:
        df = df.iloc[:-1]
    return df.iloc[-1].to_dict() if len(df) else {}


def plan_orders(targets: dict[str, float], positions: dict[str, float], equity: float,
                prices: dict[str, float], reason: str = "") -> tuple[list[Order], list[str]]:
    """Whole-share orders to move `positions` to `targets` (weights of equity). Returns (orders, warnings)."""
    warns, orders = [], []
    names = set(targets) | set(positions)
    for t in sorted(names):
        p = prices.get(t)
        if p is None or not math.isfinite(p) or p <= 0:
            warns.append(f"{t}: no price, skipped")
            continue
        want = math.floor(targets.get(t, 0.0) * equity / p)
        have = positions.get(t, 0.0)
        d = want - have
        if abs(d) >= 1 or (want == 0 and have != 0):
            orders.append(Order(t, d if want else -have, p, reason))
    sells = [o for o in orders if o.qty < 0]
    buys = [o for o in orders if o.qty > 0]
    return sells + buys, warns


def check_limits(orders: list[Order], equity: float, escalation: bool) -> list[str]:
    errs = []
    for o in orders:
        if o.qty > 0 and o.notional > MAX_ORDER_FRAC * equity:
            errs.append(f"{o.ticker}: buy ${o.notional:,.0f} exceeds {MAX_ORDER_FRAC:.0%} of equity")
    turnover = sum(o.notional for o in orders) / max(equity, 1)
    cap = MAX_TURNOVER_ESCALATION if escalation else MAX_TURNOVER
    if turnover > cap:
        errs.append(f"turnover {turnover:.0%} exceeds cap {cap:.0%}")
    return errs


def _log(entry: dict):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with (LOG_DIR / f"{date.today()}.jsonl").open("a") as f:
        f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), **entry}, default=str) + "\n")


def make_broker(name: str, live: bool) -> Broker:
    if name == "alpaca":
        from .alpaca import AlpacaBroker
        return AlpacaBroker(live=live)
    raise ValueError(f"unknown broker '{name}' (available: alpaca). See docs/BROKERS.md to add one.")


def cli(action: str, strategy: str, broker_name: str, live: bool = False, execute: bool = False,
        broker: Broker | None = None, confirm=input) -> list[Order]:
    if live and os.environ.get("QTS_ALLOW_LIVE") != "1":
        raise SystemExit("Live trading refused: set QTS_ALLOW_LIVE=1 in the environment as well as --live.")
    br = broker or make_broker(broker_name, live)
    acct = br.account()
    pos = br.positions()
    print(f"[{br.name}{' LIVE' if br.live else ' paper'}] equity ${acct['equity']:,.2f} cash ${acct['cash']:,.2f} "
          f"positions {len(pos)}")
    if action == "status":
        for t, q in sorted(pos.items()):
            print(f"  {t:6s} {q:10.2f}")
        return []
    tg = load_targets(strategy)
    if not tg["targets"]:
        print(f"[{strategy}] no pending decision: nothing to mirror today (the strategy rebalances weekly).")
        return []
    if tg["decided"] != tg["last_processed"]:
        raise SystemExit(f"stale decision ({tg['decided']} vs last close {tg['last_processed']}); run paper first")
    prices = last_prices(set(tg["targets"]) | set(pos))
    orders, warns = plan_orders(tg["targets"], pos, acct["equity"], prices, tg["reason"])
    errs = check_limits(orders, acct["equity"], escalation="escalat" in tg["reason"] or "hard-stop" in tg["reason"])
    print(f"[{strategy}] decision {tg['decided']} ({tg['reason']}): {len(orders)} orders")
    for o in orders:
        print(f"  {o.side.upper():4s} {abs(o.qty):8.0f} {o.ticker:6s} ~${o.notional:,.0f}")
    for w in warns + errs:
        print("  ! " + w)
    _log(dict(action=action, strategy=strategy, broker=br.name, live=br.live, equity=acct["equity"],
              orders=[o.__dict__ for o in orders], warnings=warns, errors=errs, execute=execute))
    if action == "plan" or not execute:
        print("dry run: nothing sent (add --execute to submit)")
        return orders
    if (ROOT / "KILL_SWITCH").exists():
        raise SystemExit("KILL_SWITCH file present: refusing to send orders")
    if errs:
        raise SystemExit("safety limits violated; nothing sent")
    if acct.get("blocked"):
        raise SystemExit("broker reports the account is blocked")
    if br.live and confirm(f"Type the strategy name '{strategy}' to send LIVE orders: ").strip() != strategy:
        raise SystemExit("confirmation mismatch; nothing sent")
    tif = "day" if br.market_is_open() else "opg"
    for o in orders:
        try:
            r = br.submit(o, time_in_force=tif)
            _log(dict(action="submitted", order=o.__dict__, response=r))
            print(f"  sent {o.side} {abs(o.qty):.0f} {o.ticker}: {r.get('status', 'ok')}")
        except Exception as e:
            _log(dict(action="error", order=o.__dict__, error=str(e)))
            print(f"  FAILED {o.ticker}: {e}")
    return orders
