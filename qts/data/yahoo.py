"""Yahoo Finance daily data provider (free; swap for Polygon/Databento later)."""
from __future__ import annotations

import time

import pandas as pd
import yfinance as yf

from .base import BaseDataProvider, Panel


def _clean_index(df: pd.DataFrame) -> pd.DataFrame:
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    return df


def _empty_tickers(df: pd.DataFrame, tickers) -> list[str]:
    """Requested tickers without a single close in a downloaded frame."""
    close = df["Close"]
    return [t for t in tickers if t not in close or not close[t].notna().any()]


class YahooProvider(BaseDataProvider):
    def __init__(self, retries: int = 3, pause_s: float = 2.0):
        self.retries, self.pause_s = retries, pause_s

    def _download(self, tickers, start):
        last = None
        for i in range(self.retries):
            try:
                df = yf.download(tickers, start=start, auto_adjust=False, actions=True,
                                 progress=False, group_by="column", threads=True)
                if df is not None and len(df):
                    return df
            except Exception as e:  # network hiccup
                last = e
            time.sleep(2 ** (i + 1))
        raise RuntimeError(f"Yahoo download failed: {last}")

    def _refetch_empty(self, df: pd.DataFrame, tickers, start) -> pd.DataFrame:
        """A large batch often comes back with one ticker empty although Yahoo has its prices. yfinance only logs
        that, so ask again for the empty ones, one at a time. What is still empty afterwards is reported."""
        if len(tickers) < 2:
            return df
        for i in range(2):
            empty = _empty_tickers(df, tickers)
            if not empty or len(empty) == len(tickers):
                break
            time.sleep(self.pause_s * (i + 1))
            for t in empty:
                try:
                    one = yf.download([t], start=start, auto_adjust=False, actions=True, progress=False,
                                      group_by="column", threads=False)
                except Exception:       # still unavailable: reported below
                    continue
                if one is None or not len(one) or _empty_tickers(one, [t]):
                    continue
                df = pd.concat([df.drop(columns=t, level=1, errors="ignore"), _clean_index(one)], axis=1).sort_index()
                print(f"[data] {t}: no prices in the batch download, fetched again on its own")
        empty = _empty_tickers(df, tickers)
        if empty:
            print(f"[data] WARNING: Yahoo returned no prices for {', '.join(empty)}")
        return df

    def daily_panel(self, tickers: list[str], start: str) -> Panel:
        df = self._refetch_empty(_clean_index(self._download(list(tickers), start)), list(tickers), start)
        g = lambda f: df[f].reindex(columns=tickers).astype(float)
        close, adj = g("Close"), g("Adj Close")
        factor = (adj / close).where(close > 0)
        div = g("Dividends").fillna(0.0) if "Dividends" in df.columns.get_level_values(0) else close * 0
        spl = g("Stock Splits").fillna(0.0) if "Stock Splits" in df.columns.get_level_values(0) else close * 0
        # drop rows where everything is missing (holidays in some feeds)
        keep = close.notna().any(axis=1)
        p = Panel(open=g("Open") * factor, high=g("High") * factor, low=g("Low") * factor,
                  close=adj, volume=g("Volume"), raw_open=g("Open"), raw_close=close,
                  dividends=div, splits=spl)
        return Panel(**{f: getattr(p, f).loc[keep] for f in Panel.FIELDS})
