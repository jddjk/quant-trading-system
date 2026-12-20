"""Ranking of every listed US non-financial stock (price >= $5, market cap >= $300M; about 1,600) by the value
composite of reports/value/VALUE_STOCKS.md, with the numbers and warning signs behind each rank.

    python -m qts.research.stock_screen                  # rebuild from the data on this PC (a few minutes)
    python -m qts.research.stock_screen --prices --sec   # download fresh prices and SEC data first (about 1 hour)

The dashboard reads <home>/QTS/data/stocks/screen.parquet (written by value_stocks). The autopilot refreshes it
once a month in the background (settings: stock_screen_monthly). This is a screen, not a forecast: the study
found that cheap stocks did not beat SPY over 2012-2026, while the warning signs did flag 5-18x more blow-ups.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import stock_data as SD

SCREEN = SD.DATA / "screen.parquet"
FLAG_TEXT = {
    "f_low": "weak fundamentals (Piotroski F-score <= 3 of 9)",
    "distress": "distress zone (Altman Z'' < 1.1)",
    "coverage": "EBIT covers interest less than 1.5x",
    "accruals": "earnings well above cash flow (accruals > 5% of assets)",
    "mscore": "earnings-manipulation pattern (Beneish M-score > -1.78)",
    "dilution": "share count up more than 10% in a year",
    "filing": "filing trouble: late 10-K/10-Q, restatement or delisting notice",
    "momentum": "price trend in the bottom 20% (12-1 month return)",
}
FLAGS = list(FLAG_TEXT)


def sector(sic) -> str:
    if sic is None or not np.isfinite(sic):
        return ""
    s = int(sic)
    for lo, hi, name in ((1311, 1389, "Energy"), (2900, 2999, "Energy"), (2830, 2836, "Pharma & biotech"),
                         (3570, 3579, "Tech hardware"), (3670, 3679, "Semiconductors & electronics"),
                         (3710, 3716, "Autos"), (3720, 3729, "Aerospace & defense"), (3840, 3851, "Medical devices"),
                         (7370, 7379, "Software & IT services"), (8000, 8099, "Health services"),
                         (100, 999, "Agriculture"), (1000, 1499, "Mining"), (1500, 1799, "Construction"),
                         (2000, 2399, "Consumer goods"), (2400, 2799, "Materials & paper"),
                         (2800, 2899, "Chemicals"), (3000, 3999, "Industrials & machinery"),
                         (4000, 4799, "Transportation"), (4800, 4899, "Telecom & media"), (4900, 4999, "Utilities"),
                         (5000, 5199, "Wholesale"), (5200, 5999, "Retail"), (7000, 8999, "Services")):
        if lo <= s <= hi:
            return name
    return "Other"


def verdict(value_rank: float, trap: float) -> str:
    if trap >= 3:
        return f"value-trap risk ({int(trap)} warning signs)"
    if value_rank >= 0.7:
        return "cheap, clean" if trap <= 1 else "cheap, 2 warning signs"
    if value_rank <= 0.3:
        return "expensive" + ("" if trap <= 1 else f", {int(trap)} warning signs")
    return "middle" + ("" if trap <= 1 else f", {int(trap)} warning signs")


def _p(x, d=1):
    return "n/a" if x is None or not np.isfinite(x) else f"{x * 100:.{d}f}%"


def reasons(r: pd.Series) -> str:
    """Plain-language basis of one stock's rank."""
    parts = [f"EBIT/EV {_p(r['ebit_ev'])}, FCF yield {_p(r['fcf_p'])}, earnings yield {_p(r['e_p'])}, "
             f"book/market {r['b_m']:.2f}" if np.isfinite(r["b_m"]) else
             f"EBIT/EV {_p(r['ebit_ev'])}, FCF yield {_p(r['fcf_p'])}, earnings yield {_p(r['e_p'])}"]
    q = []
    if np.isfinite(r.get("f_score", np.nan)):
        q.append(f"F-score {r['f_score']:.0f}/9")
    if np.isfinite(r.get("z2", np.nan)):
        q.append(f"Z'' {r['z2']:.1f}")
    if np.isfinite(r.get("int_cover", np.nan)):
        q.append(f"interest cover {r['int_cover']:.1f}x")
    if np.isfinite(r.get("mom", np.nan)):
        q.append(f"12-1m return {r['mom'] * 100:+.0f}%")
    if q:
        parts.append(", ".join(q))
    on = [FLAG_TEXT[f] for f in FLAGS if r.get(f) == 1]
    parts.append("warning signs: " + "; ".join(on) if on else "no warning signs")
    return ". ".join(parts)


def load(path: Path | None = None) -> pd.DataFrame | None:
    """The latest screen with ranks (1 = cheapest), percentiles, verdict and reasons; None if not built yet."""
    p = path or SCREEN
    if not p.exists():
        return None
    s = pd.read_parquet(p)
    s = s.sort_values("value", ascending=False).reset_index(drop=True)
    s["rank"] = np.arange(1, len(s) + 1)
    s["of"] = len(s)
    s["value_pct"] = s["value"].rank(pct=True)
    s["quality_pct"] = s["quality"].rank(pct=True)
    s["momentum_pct"] = s["mom"].rank(pct=True)
    s["sector"] = s["sic"].map(sector)
    s["verdict"] = [verdict(v, t) for v, t in zip(s["value_pct"], s["trap"])]
    s["warning_signs"] = [", ".join(f for f in FLAGS if r[f] == 1) for _, r in s[FLAGS].iterrows()]
    s["reasons"] = [reasons(r) for _, r in s.iterrows()]
    return s


def lookup(ticker: str, screen: pd.DataFrame | None = None) -> dict:
    s = load() if screen is None else screen
    t = ticker.strip().upper()
    if s is None:
        return dict(ticker=t, found=False, why="stock screen not built yet (python -m qts.research.stock_screen)")
    hit = s[s["ticker"] == t]
    if hit.empty:
        return dict(ticker=t, found=False, why="not in the screen: it covers US-listed non-financial common stocks "
                    "with price >= $5, market cap >= $300M and a 10-K in the last 18 months (no ETFs, banks, "
                    "insurers, REITs or funds)")
    r = hit.iloc[0]
    return dict(ticker=t, found=True, **{k: r[k] for k in r.index if k != "ticker"})


# --------------------------------------------------------------------------------------------- refresh
def refresh(prices: bool = False, sec: bool = False, out: Path | None = None) -> None:
    from . import value_stocks as V
    if prices:
        SD.fetch_prices(fresh=True)
    if sec:
        SD.main(["sec"])
    V.main(["--out", str(out or (Path.home() / "QTS" / "research" / "value_stocks"))])
    print(f"[stock_screen] {SCREEN}", flush=True)


def start_background(prices: bool = True, sec: bool = True, log: Path | None = None) -> subprocess.Popen | None:
    """Start a refresh in its own process (the dashboard and the autopilot do not wait for it)."""
    lock = SD.DATA / "screen.lock"
    if lock.exists() and (pd.Timestamp.now() - pd.Timestamp(lock.stat().st_mtime, unit="s")).total_seconds() < 4 * 3600:
        return None
    SD.DATA.mkdir(parents=True, exist_ok=True)
    lock.write_text("running")
    log = log or (SD.DATA / "screen_refresh.log")
    args = [sys.executable, "-m", "qts.research.stock_screen"] + (["--prices"] if prices else []) + \
        (["--sec"] if sec else [])
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    cwd = str(Path(__file__).resolve().parents[2])
    return subprocess.Popen(args, stdout=open(log, "w"), stderr=subprocess.STDOUT, cwd=cwd, creationflags=flags)


def stale(now: pd.Timestamp | None = None) -> bool:
    """True when the screen is older than the last finished month."""
    if not SCREEN.exists():
        return True
    now = now or pd.Timestamp.now()
    try:
        m = pd.Period(pd.read_parquet(SCREEN, columns=["month"])["month"].iloc[0], "M")
    except Exception:
        return True
    return m < (now.to_period("M") - 1)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--prices", action="store_true", help="download fresh Yahoo prices first (~25 min)")
    ap.add_argument("--sec", action="store_true", help="download fresh SEC data first (~30 min)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    try:
        refresh(a.prices, a.sec, Path(a.out) if a.out else None)
    finally:
        (SD.DATA / "screen.lock").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
