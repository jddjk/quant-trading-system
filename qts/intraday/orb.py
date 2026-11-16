"""5-minute Opening Range Breakout (ORB) backtest, after Zarattini & Aziz (2023), with your broker's real costs.

    python -m qts.intraday.orb                         # last 60 days, Yahoo 5-minute bars (QQQ, TQQQ)
    python -m qts.intraday.orb --source alpaca --start 2016-01-01   # years of data (free Alpaca key needed)

Rules: the first 5-minute candle (09:30-09:35 New York) sets the direction (up candle -> long, down -> short,
doji -> no trade). Enter at the open of the second candle; stop at the other end of the first candle
(R = entry - stop); exit at entry + k R (k = 2 or 10) or at the 16:00 close. If a bar touches both, the stop is
assumed first. Size: risk 1% of equity per trade, capped at `max_lev` x equity.
Costs: Toss (0.25% commission per side + half-spread) or the paper's ($0.0005/share, no spread).
"""
from __future__ import annotations

import argparse
import os
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ORB:
    target_r: float | None = 2.0       # None = hold to the close
    long_only: bool = False
    risk: float = 0.01
    max_lev: float = 1.0
    commission: float = 0.0025         # fraction per side (Toss); 0 with per_share > 0 = paper costs
    per_share: float = 0.0
    half_spread: float = 0.0001


def regular(bars: pd.DataFrame) -> pd.DataFrame:
    b = bars.copy()
    b.index = b.index.tz_convert("America/New_York")
    m = b.index.hour * 60 + b.index.minute
    return b[(m >= 570) & (m < 960)]


def backtest(bars: pd.DataFrame, p: ORB) -> pd.DataFrame:
    """bars: 5-minute OHLC of one symbol (columns Open High Low Close). Returns one row per trading day."""
    b = regular(bars)
    out, eq = [], 1.0
    for day, g in b.groupby(b.index.date):
        if len(g) < 3 or g.index[0].hour * 60 + g.index[0].minute != 570:
            continue
        f = g.iloc[0]
        if f.Close == f.Open:
            continue
        side = 1 if f.Close > f.Open else -1
        if p.long_only and side < 0:
            out.append(dict(date=day, side=0, r=0.0, ret=0.0, equity=eq, stop_pct=np.nan, outcome="no trade"))
            continue
        entry = float(g.iloc[1].Open)
        stop = float(f.Low) if side > 0 else float(f.High)
        R = (entry - stop) * side
        if R <= 0:
            continue
        target = entry + side * p.target_r * R if p.target_r else None
        exit_px, outcome = float(g.iloc[-1].Close), "close"
        for _, bar in g.iloc[1:].iterrows():
            hit_stop = (bar.Low <= stop) if side > 0 else (bar.High >= stop)
            hit_tgt = target is not None and ((bar.High >= target) if side > 0 else (bar.Low <= target))
            if hit_stop:
                exit_px, outcome = stop, "stop"
                break
            if hit_tgt:
                exit_px, outcome = target, "target"
                break
        shares_val = min(p.risk / (R / entry), p.max_lev)          # position value as a fraction of equity
        gross = side * (exit_px / entry - 1)
        cost = 2 * (p.commission + p.half_spread) + (2 * p.per_share / entry)
        ret = shares_val * (gross - cost)
        eq *= 1 + ret
        out.append(dict(date=day, side=side, r=side * (exit_px - entry) / R, ret=ret, equity=eq,
                        stop_pct=R / entry, cost_r=cost / (R / entry), outcome=outcome, size=shares_val))
    return pd.DataFrame(out)


def summary(t: pd.DataFrame) -> dict:
    tr = t[t.side != 0]
    if not len(tr):
        return {}
    days = len(t)
    yrs = days / 252
    eq = t.equity
    return dict(trades=len(tr), win_rate=(tr.r > 0).mean(), avg_R_gross=tr.r.mean(),
                cost_in_R=tr.cost_r.median(), median_stop_pct=tr.stop_pct.median(),
                avg_size=tr["size"].mean(), total=eq.iloc[-1] - 1,
                cagr=eq.iloc[-1] ** (1 / yrs) - 1 if yrs > 0.5 else np.nan,
                mdd=(eq / eq.cummax() - 1).min(),
                breakeven_win_rate=((1 + tr.cost_r.median()) / (1 + tr.r[tr.r > 0].mean() if (tr.r > 0).any() else 3)))


def yahoo(sym: str, period="60d") -> pd.DataFrame:
    import yfinance as yf
    d = yf.download(sym, period=period, interval="5m", prepost=False, progress=False, auto_adjust=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d[["Open", "High", "Low", "Close"]]


def alpaca(sym: str, start: str, end: str | None = None, feed: str = "sip") -> pd.DataFrame:
    """5-minute bars from Alpaca market data (free key: APCA_API_KEY_ID / APCA_API_SECRET_KEY)."""
    import requests
    h = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
    params = dict(symbols=sym, timeframe="5Min", start=start, limit=10000, adjustment="all", feed=feed)
    if end:
        params["end"] = end
    rows, tok = [], None
    while True:
        if tok:
            params["page_token"] = tok
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", headers=h, params=params, timeout=60)
        r.raise_for_status()
        j = r.json()
        rows += (j.get("bars") or {}).get(sym, [])
        tok = j.get("next_page_token")
        if not tok:
            break
    d = pd.DataFrame(rows)
    d.index = pd.to_datetime(d["t"], utc=True)
    return d.rename(columns={"o": "Open", "h": "High", "l": "Low", "c": "Close"})[["Open", "High", "Low", "Close"]]


VARIANTS = {
    "2R, long+short, Toss costs": ORB(target_r=2.0),
    "2R, long only, Toss costs": ORB(target_r=2.0, long_only=True),
    "10R, long+short, Toss costs": ORB(target_r=10.0),
    "2R, long+short, paper costs": ORB(target_r=2.0, commission=0.0, per_share=0.0005, half_spread=0.0),
    "10R, long+short, paper costs": ORB(target_r=10.0, commission=0.0, per_share=0.0005, half_spread=0.0),
    "10R, paper costs, 4x margin (as in the paper)": ORB(target_r=10.0, commission=0.0, per_share=0.0005,
                                                          half_spread=0.0, max_lev=4.0),
}


def run(source="yahoo", start="2016-01-01", symbols=("QQQ", "TQQQ"), out="reports/intraday/orb_summary.csv"):
    rows = {}
    for s in symbols:
        bars = yahoo(s) if source == "yahoo" else alpaca(s, start)
        for name, p in VARIANTS.items():
            if s == "TQQQ":
                p = ORB(**{**p.__dict__, "half_spread": p.half_spread * 2 if p.half_spread else 0.0})
            t = backtest(bars, p)
            rows[(s, name)] = summary(t)
    tab = pd.DataFrame(rows).T
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tab.to_csv(out)
    with pd.option_context("display.width", 200):
        print(tab.astype(float).round(3).to_string())
    return tab


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="yahoo", choices=["yahoo", "alpaca"])
    ap.add_argument("--start", default="2016-01-01")
    a = ap.parse_args()
    run(a.source, a.start, out="reports/intraday/orb_summary.csv" if a.source == "yahoo"
        else "reports/intraday/orb_summary_alpaca.csv")
