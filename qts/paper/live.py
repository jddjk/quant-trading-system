"""Read-only intraday view of the paper accounts at live market prices.

    python -m qts paper live [--watch 300]

The engine records fills and closing values once a day (after the close). During the session this view
estimates each account's value now: if an account has orders queued and today's session has opened, they are
treated as filled at today's open (as the simulation will record them tonight). Costs are ignored, so the
numbers are estimates. Nothing is written or traded.
"""
from __future__ import annotations

import json
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from ..config import PAPER_DIR

NY = ZoneInfo("America/New_York")


def _quotes(tickers: list[str]) -> tuple[pd.Series, pd.Series, pd.Timestamp | None]:
    import yfinance as yf
    df = yf.download(tickers, period="2d", interval="1m", auto_adjust=False, progress=False, prepost=False)
    if df is None or df.empty:
        return pd.Series(dtype=float), pd.Series(dtype=float), None
    close = df["Close"] if isinstance(df.columns, pd.MultiIndex) else df[["Close"]].set_axis(tickers, axis=1)
    open_ = df["Open"] if isinstance(df.columns, pd.MultiIndex) else df[["Open"]].set_axis(tickers, axis=1)
    idx = close.index.tz_convert(NY) if close.index.tz is not None else close.index
    close.index = open_.index = idx
    today = idx[-1].normalize()
    today_rows = idx.normalize() == today
    first_open = open_[today_rows].bfill().iloc[0] if today_rows.any() else pd.Series(dtype=float)
    return close.ffill().iloc[-1], first_open, idx[-1]


def estimate(acct_dir, last: pd.Series, open_today: pd.Series, session_day) -> dict | None:
    st_path = acct_dir / "state.json"
    led_path = acct_dir / "ledger.csv"
    if not st_path.exists() or not led_path.exists():
        return None
    st = json.loads(st_path.read_text())
    eng = st["engine"]
    shares = dict(eng["portfolio"]["shares"])
    cash = float(eng["portfolio"]["cash"])
    led = pd.read_csv(led_path)
    prev_nav = float(led["nav"].iloc[-1])
    pend = eng.get("pending")
    note = ""
    if pend and session_day is not None and str(session_day.date()) > pend["decided"] and len(open_today):
        nav_open = cash + sum(q * float(open_today.get(t, last.get(t, 0.0))) for t, q in shares.items())
        investable = nav_open - float(eng["portfolio"].get("dry_powder", 0.0))
        new = {}
        for t, w in pend["targets"].items():
            p = float(open_today.get(t, float("nan")))
            if p == p and p > 0:
                new[t] = w * investable / p
        cash = nav_open - sum(q * float(open_today.get(t)) for t, q in new.items())
        shares = new
        note = "est. fills at today's open"
    nav = cash + sum(q * float(last.get(t, float("nan"))) for t, q in shares.items()
                     if pd.notna(last.get(t, float("nan"))))
    return dict(account=acct_dir.name, nav=nav, today=nav / prev_nav - 1, since_start=nav / 100_000 - 1,
                positions=len(shares), note=note)


def show(watch: int = 0):
    while True:
        accts = [d for d in sorted(PAPER_DIR.iterdir()) if (d / "state.json").exists()] if PAPER_DIR.exists() else []
        if not accts:
            print(f"No paper accounts in {PAPER_DIR}. Run `qts paper run` (or the autopilot) first.")
            return
        tickers = set(["SPY", "QQQ"])
        for d in accts:
            e = json.loads((d / "state.json").read_text())["engine"]
            tickers |= set(e["portfolio"]["shares"]) | set((e.get("pending") or {}).get("targets", {}))
        last, opn, ts = _quotes(sorted(tickers))
        rows = [r for d in accts if (r := estimate(d, last, opn, ts)) is not None]
        t = pd.DataFrame(rows).sort_values("since_start", ascending=False)
        print(f"\n=== Paper accounts at live prices: {ts:%Y-%m-%d %H:%M} New York (estimates) ===")
        for b in ("SPY", "QQQ"):
            try:
                closes = last.get(b)
                print(f"  {b}: {closes:,.2f}")
            except Exception:
                pass
        print(f"{'account':26s} {'NAV':>12s} {'today':>8s} {'since start':>12s} {'pos':>4s}  note")
        for _, r in t.iterrows():
            print(f"{r.account:26s} {r.nav:12,.0f} {r.today*100:7.2f}% {r.since_start*100:11.2f}% {r.positions:4d}  {r.note}")
        if not watch:
            return
        time.sleep(watch)
