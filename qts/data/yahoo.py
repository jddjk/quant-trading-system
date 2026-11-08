"""Yahoo Finance daily data provider (free; swap for Polygon/Databento later)."""
from __future__ import annotations

import time

import pandas as pd
import yfinance as yf

from .base import BaseDataProvider, Panel


class YahooProvider(BaseDataProvider):
    def __init__(self, retries: int = 3):
        self.retries = retries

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

    def daily_panel(self, tickers: list[str], start: str) -> Panel:
        df = self._download(list(tickers), start)
        df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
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
