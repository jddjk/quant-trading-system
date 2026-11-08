"""Alpaca REST v2 adapter (https://docs.alpaca.markets). Paper by default.

Credentials come from environment variables (never from files in the repo):
  APCA_API_KEY_ID, APCA_API_SECRET_KEY
Paper endpoint: https://paper-api.alpaca.markets   Live: https://api.alpaca.markets
"""
from __future__ import annotations

import os

import requests

from .base import Broker, Order

PAPER_URL = "https://paper-api.alpaca.markets"
LIVE_URL = "https://api.alpaca.markets"

TO_BROKER = {"BRK-B": "BRK.B"}
FROM_BROKER = {v: k for k, v in TO_BROKER.items()}


class AlpacaBroker(Broker):
    name = "alpaca"

    def __init__(self, live: bool = False, session: requests.Session | None = None):
        self.live = live
        self.base = LIVE_URL if live else PAPER_URL
        key, secret = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
        if not key or not secret:
            raise RuntimeError("Set APCA_API_KEY_ID and APCA_API_SECRET_KEY (see docs/BROKERS.md)")
        self.s = session or requests.Session()
        self.s.headers.update({"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})

    def _req(self, method, path, **kw):
        r = self.s.request(method, self.base + path, timeout=30, **kw)
        if r.status_code >= 400:
            raise RuntimeError(f"Alpaca {method} {path} -> {r.status_code}: {r.text[:300]}")
        return r.json() if r.text else {}

    def account(self):
        a = self._req("GET", "/v2/account")
        return dict(equity=float(a["equity"]), cash=float(a["cash"]), buying_power=float(a["buying_power"]),
                    status=a.get("status"), blocked=a.get("trading_blocked") or a.get("account_blocked"))

    def positions(self):
        return {FROM_BROKER.get(p["symbol"], p["symbol"]): float(p["qty"]) for p in self._req("GET", "/v2/positions")}

    def submit(self, order: Order, time_in_force: str = "opg"):
        body = dict(symbol=TO_BROKER.get(order.ticker, order.ticker), qty=str(abs(int(order.qty))),
                    side=order.side, type="market", time_in_force=time_in_force,
                    client_order_id=f"qts-{order.ticker}-{os.urandom(4).hex()}")
        return self._req("POST", "/v2/orders", json=body)

    def open_orders(self):
        return self._req("GET", "/v2/orders", params={"status": "open"})

    def cancel_all(self):
        self._req("DELETE", "/v2/orders")

    def market_is_open(self):
        return bool(self._req("GET", "/v2/clock").get("is_open"))
