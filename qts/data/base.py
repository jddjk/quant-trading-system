"""Abstract provider interface (Stage 1 plugin boundary)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd


@dataclass
class Panel:
    """Wide date x ticker frames.

    open/high/low/close: dividend+split adjusted (total-return) prices.
    raw_open/raw_close:  split-adjusted, dividend-unadjusted (tradable) prices.
    dividends: cash dividend per share on ex-date; splits: split ratio on date (0 = none).
    """
    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    volume: pd.DataFrame
    raw_open: pd.DataFrame
    raw_close: pd.DataFrame
    dividends: pd.DataFrame
    splits: pd.DataFrame

    FIELDS = ("open", "high", "low", "close", "volume", "raw_open", "raw_close", "dividends", "splits")

    def upto(self, date) -> "Panel":
        return Panel(**{f: getattr(self, f).loc[:date] for f in self.FIELDS})

    @property
    def dates(self) -> pd.DatetimeIndex:
        return self.close.index


class BaseDataProvider(ABC):
    @abstractmethod
    def daily_panel(self, tickers: list[str], start: str) -> Panel: ...


class BaseMacroProvider(ABC):
    @abstractmethod
    def series(self, ids: list[str], start: str) -> pd.DataFrame: ...
