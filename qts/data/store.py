"""Parquet cache + one-call loader for everything the system needs."""
from __future__ import annotations

import time
from dataclasses import dataclass

import pandas as pd

from ..config import CACHE_DIR, CFG
from ..universe import UNIVERSE
from .base import Panel
from .fred import FredProvider
from .yahoo import YahooProvider


@dataclass
class MarketData:
    stocks: Panel      # tradable universe
    bonds: Panel       # tradable ETFs: SHY/IEF/TLT/LQD + SPY/QQQ (CFG.fund_tickers)
    context: Panel     # SPY, QQQ, VIX, VIX3M, HYG, IEF
    macro: pd.DataFrame
    extra: Panel | None = None   # optional extra tradables (leveraged ETFs, qts/letf.py)

    def upto(self, date) -> "MarketData":
        return MarketData(self.stocks.upto(date), self.bonds.upto(date),
                          self.context.upto(date), self.macro.loc[:date],
                          self.extra.upto(date) if self.extra is not None else None)

    def tradable(self) -> list[Panel]:
        return [self.stocks, self.bonds] + ([self.extra] if self.extra is not None else [])


def _lost_tickers(d, p: Panel) -> list[str]:
    """Tickers with prices in the cached panel `d` and none at all in the new download `p`."""
    try:
        old = pd.read_pickle(d / "close.pkl")
    except Exception:         # no cache yet, or unreadable: nothing to protect
        return []
    return [t for t in p.close if t in old and old[t].notna().any() and not p.close[t].notna().any()]


def _cached_panel(name, tickers, start, max_age_h, provider):
    d = CACHE_DIR / name
    marker = d / "_stamp"
    fresh = marker.exists() and (time.time() - marker.stat().st_mtime) < max_age_h * 3600
    if fresh and all((d / f"{f}.pkl").exists() for f in Panel.FIELDS):
        return Panel(**{f: pd.read_pickle(d / f"{f}.pkl") for f in Panel.FIELDS})
    p = provider.daily_panel(list(tickers), start)
    lost = _lost_tickers(d, p)
    if lost:          # keep the complete cache (and its old stamp, so the next call downloads again)
        print(f"[data] {name}: cache not updated, {', '.join(lost)} had prices before and have none now")
        return p
    d.mkdir(parents=True, exist_ok=True)
    for f in Panel.FIELDS:
        getattr(p, f).to_pickle(d / f"{f}.pkl")
    marker.touch()
    return p


def load_market_data(start: str | None = None, max_age_h: float = 12.0) -> MarketData:
    start = start or CFG.start
    yp = YahooProvider()
    stocks = _cached_panel("stocks", UNIVERSE, start, max_age_h, yp)
    bonds = _cached_panel("funds", CFG.fund_tickers, start, max_age_h, yp)
    ctx = _cached_panel("context", CFG.context_tickers, start, max_age_h, yp)
    try:
        from ..letf import LETF_TICKERS
        extra = _cached_panel("letf", LETF_TICKERS, start, max_age_h, yp)
    except Exception as e:   # optional: only the leveraged tiers need it
        print(f"[data] leveraged-ETF data unavailable: {e}")
        extra = None
    mpath = CACHE_DIR / "macro.pkl"
    if mpath.exists() and (time.time() - mpath.stat().st_mtime) < max_age_h * 3600:
        macro = pd.read_pickle(mpath)
    else:
        macro = FredProvider().series(list(CFG.fred_series), start)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        if len(macro):
            macro.to_pickle(mpath)
    # align everything to the stock trading calendar
    idx = stocks.close.index[stocks.close.notna().sum(axis=1) > 10]
    al = lambda p: Panel(**{f: getattr(p, f).reindex(idx) for f in Panel.FIELDS})
    stocks, bonds, ctx = al(stocks), al(bonds), al(ctx)
    extra = al(extra) if extra is not None else None
    macro = macro.reindex(idx, method="ffill") if len(macro) else pd.DataFrame(index=idx)
    return MarketData(stocks, bonds, ctx, macro, extra)
