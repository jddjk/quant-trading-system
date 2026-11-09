"""Broker interface. Implementations: AlpacaBroker (paper + live). Add others (IBKR, KIS) here."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Order:
    ticker: str
    qty: float          # positive = buy, negative = sell
    est_price: float
    reason: str = ""

    @property
    def side(self) -> str:
        return "buy" if self.qty > 0 else "sell"

    @property
    def notional(self) -> float:
        return abs(self.qty) * self.est_price


class Broker(ABC):
    name = "abstract"
    live = False                 # True = real money (requires `qts broker arm`)
    supports_fractional = False  # fractional quantities
    buy_by_amount = False        # buys are sent as a dollar amount

    @abstractmethod
    def account(self) -> dict:
        """{'equity': float, 'cash': float, 'buying_power': float, 'status': str}"""

    @abstractmethod
    def positions(self) -> dict[str, float]:
        """{ticker: shares} using this project's ticker symbols."""

    @abstractmethod
    def submit(self, order: Order, time_in_force: str = "opg") -> dict: ...

    @abstractmethod
    def open_orders(self) -> list[dict]: ...

    @abstractmethod
    def cancel_all(self) -> None: ...

    def market_is_open(self) -> bool | None:
        return None
