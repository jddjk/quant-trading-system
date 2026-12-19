"""Point-in-time data for the global-macro study.

* FRED: each series is kept on its observation dates (`fred_obs`) so transforms (yoy, 3m change) are done on
  the native frequency; `pit()` then moves each value to the date it was published (observation + lag, see
  catalog.FRED) and forward-fills it onto the trading calendar. A decision at the close of day t only sees
  values published on or before t.
* Yahoo: adjusted opens and closes. Closes of foreign indices and FX are known by the US close. Isolated
  bad ticks (common in Yahoo FX history) are removed by a spike filter.
* Assets trade at the next open: labels are open(t+1) -> open(t+1+H), the same convention as the equity
  engine.
"""
from __future__ import annotations

import io
import os
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import requests

from ..config import CACHE_DIR
from .catalog import ASSETS, CASH, FRED, MARKET

CACHE = CACHE_DIR / "gmacro"
HIST_START = "1990-01-01"          # long history for expanding z-scores of the macro signals
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"


def _fresh(p, max_age_h):
    if os.environ.get("QTS_OFFLINE") and p.exists():
        return True
    return p.exists() and (time.time() - p.stat().st_mtime) < max_age_h * 3600


FRED_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; qts-research)", "Accept": "text/csv,*/*"}


def _fred_one(sid: str, tries: int = 5) -> pd.Series | None:
    last = None
    for i in range(tries):
        try:
            r = requests.get(FRED_URL.format(sid), headers=FRED_HEADERS, timeout=60)
            if r.status_code == 429:                         # rate limited: honour Retry-After
                time.sleep(min(60.0, float(r.headers.get("Retry-After", 5 * (i + 1)))))
                last = RuntimeError("HTTP 429")
                continue
            r.raise_for_status()
            s = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True, na_values=".").iloc[:, 0]
            return s.astype(float).dropna().rename(sid)
        except Exception as e:  # noqa: BLE001 - one missing series must not stop the study
            last = e
            time.sleep(min(30.0, 2.0 * 2 ** i))
    print(f"[gmacro] FRED {sid} unavailable: {last}")
    return None


def fred_obs(max_age_h: float = 24.0) -> dict[str, pd.Series]:
    """FRED series on their observation dates (not yet shifted by the publication lag).

    Fetched a few at a time (QTS_FRED_WORKERS, default 3), with a second, sequential pass for the failures:
    FRED rate-limits bursts, notably from cloud runners. Series that still fail keep the previous cached copy.
    QTS_FRED_REFRESH=1 refetches even when the cache is fresh (the cache then serves only as that fallback)."""
    p = CACHE / "fred_obs.pkl"
    if _fresh(p, max_age_h) and not os.environ.get("QTS_FRED_REFRESH"):
        return pd.read_pickle(p)
    with ThreadPoolExecutor(int(os.environ.get("QTS_FRED_WORKERS", "3"))) as ex:
        got = dict(zip(FRED, ex.map(_fred_one, FRED)))
    retry = [k for k, v in got.items() if v is None or not len(v)]
    if retry:
        time.sleep(10)
        for k in retry:
            got[k] = _fred_one(k)
    out = {k: v for k, v in got.items() if v is not None and len(v)}
    missing = [k for k in FRED if k not in out]
    print(f"[gmacro] FRED: {len(out)}/{len(FRED)} series fetched" + (f"; missing {', '.join(missing)}" if missing else ""))
    if p.exists() and missing:                          # keep yesterday's copy of anything that failed today
        old = pd.read_pickle(p)
        out = {**{k: v for k, v in old.items() if k not in out}, **out}
    CACHE.mkdir(parents=True, exist_ok=True)
    pd.to_pickle(out, p)
    return out


def _despike(s: pd.Series, thresh: float) -> pd.Series:
    """Drop isolated one-day jumps that reverse the next day (bad ticks), keep genuine moves."""
    x = s.dropna().copy()                    # on the series' own trading days (the frame has weekend rows for BTC)
    lr = np.log(x).diff()
    bad = (lr.abs() > thresh) & (lr.shift(-1).abs() > thresh) & (np.sign(lr) != np.sign(lr.shift(-1)))
    x[bad] = np.nan
    return x.ffill().reindex(s.index)


def market(max_age_h: float = 12.0) -> dict[str, pd.DataFrame]:
    """Adjusted daily open/close for the tradable assets and the market series."""
    p = CACHE / "market.pkl"
    if _fresh(p, max_age_h):
        return pd.read_pickle(p)
    import yfinance as yf
    tick = sorted(set(ASSETS) | set(MARKET))
    last = None
    for i in range(3):
        try:
            d = yf.download(tick, start=HIST_START, auto_adjust=True, progress=False, threads=True)
            if d is not None and len(d):
                break
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(4 * (i + 1))
    else:
        raise RuntimeError(f"Yahoo download failed: {last}")
    d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    close = d["Close"].reindex(columns=tick).sort_index()
    open_ = d["Open"].reindex(columns=tick).sort_index()
    for c in close:
        if c.endswith("=X") or c in ("DX-Y.NYB",):
            close[c] = _despike(close[c], 0.06)
        elif c.startswith("^") or c.endswith("=F") or c.endswith(".SS"):
            close[c] = _despike(close[c], 0.25)
    out = dict(close=close, open=open_.where(open_ > 0))
    CACHE.mkdir(parents=True, exist_ok=True)
    pd.to_pickle(out, p)
    return out


def pit(obs: pd.Series, lag_days: int, dates: pd.DatetimeIndex) -> pd.Series:
    """Value known at each date: observation stamped d is usable from d + lag (calendar days)."""
    s = obs.dropna().copy()
    s.index = s.index + pd.Timedelta(days=int(lag_days))
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s.reindex(s.index.union(dates)).ffill().reindex(dates)


@dataclass
class MacroData:
    dates: pd.DatetimeIndex            # US trading days since HIST_START
    close: pd.DataFrame                # adjusted closes (assets + market series), forward-filled <= 5 days
    asset_open: pd.DataFrame           # adjusted opens of the tradable assets
    fred_obs: dict                     # FRED series on observation dates
    rf: pd.Series                      # daily T-bill return (decision date indexed)
    assets: list = field(default_factory=lambda: list(ASSETS))

    def fred(self, sid: str, transform=None) -> pd.Series:
        """FRED series (optionally transformed on its native frequency), point-in-time on `dates`."""
        if sid not in self.fred_obs:
            return pd.Series(np.nan, index=self.dates, name=sid)
        s = self.fred_obs[sid]
        if transform is not None:
            s = transform(s)
        return pit(s, FRED[sid][1], self.dates).rename(sid)

    def fwd(self, H: int) -> pd.DataFrame:
        """Label: asset return open(t+1) -> open(t+1+H) minus the T-bill return over the same days."""
        o = self.asset_open
        r = o.shift(-(H + 1)) / o.shift(-1) - 1
        rf_h = (1 + self.rf).rolling(H).apply(np.prod, raw=True).shift(-(H + 1)) - 1
        return r.sub(rf_h, axis=0)

    def open_returns(self) -> pd.DataFrame:
        return self.asset_open.shift(-1) / self.asset_open - 1


def build(max_age_h: float = 12.0) -> MacroData:
    m = market(max_age_h)
    close, open_ = m["close"], m["open"]
    dates = close["SPY"].dropna().index
    dates = dates.union(close["^SPX"].dropna().index[close["^SPX"].dropna().index < dates[0]])
    dates = dates[dates >= HIST_START]
    close = close.reindex(dates).ffill(limit=5)
    asset_open = open_.reindex(index=dates, columns=list(ASSETS))
    asset_open = asset_open.where(close[list(ASSETS)].notna())
    irx = close["^IRX"].ffill()
    rf = (irx / 100 / 252).fillna(0.0)
    return MacroData(dates, close, asset_open, fred_obs(max_age_h * 2), rf)


__all__ = ["MacroData", "build", "pit", "fred_obs", "market", "CASH"]
