"""Toss Securities (토스증권) Open API adapter, written against the official spec v1.2.28
(https://openapi.tossinvest.com/openapi-docs/latest/openapi.json).

IMPORTANT: Toss has no sandbox / paper environment. Every order placed here is REAL.

Credentials come only from environment variables (never files in the repository):
    TOSS_CLIENT_ID, TOSS_CLIENT_SECRET          (issued in the Toss Securities app/console)
    TOSS_ACCOUNT_SEQ                            (optional; default: the first BROKERAGE account)
Token handling follows the spec: client-credentials grant, one valid token per client (re-issuing
invalidates the previous one), so the token is cached in <data folder>/.secrets/toss_token.json (0600)
and reused until shortly before it expires.
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timedelta, timezone
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

import requests

from ..config import ROOT
from .base import Broker, Order

BASE = "https://openapi.tossinvest.com"
KST = timezone(timedelta(hours=9))


class TossError(RuntimeError):
    pass


class TossBroker(Broker):
    name = "toss"
    live = True                    # no paper environment exists
    supports_fractional = True     # US: amount-based market buys, fractional market sells
    buy_by_amount = True

    def __init__(self, session: requests.Session | None = None, token_path: Path | None = None):
        self.cid = os.environ.get("TOSS_CLIENT_ID")
        self.secret = os.environ.get("TOSS_CLIENT_SECRET")
        if not self.cid or not self.secret:
            raise TossError(
                "Toss API key not found in this window. Set it once (PowerShell or Command Prompt), then OPEN A NEW "
                "window:\n  setx TOSS_CLIENT_ID \"your-client-id\"\n  setx TOSS_CLIENT_SECRET \"your-client-secret\"\n"
                "For the current PowerShell window only: $env:TOSS_CLIENT_ID = \"...\" (no space after 'env:'). "
                "See docs/TOSS_SETUP.md, Step 2.")
        self.s = session or requests.Session()
        self.token_path = token_path or (ROOT / ".secrets" / "toss_token.json")
        self._token = None
        self._account = os.environ.get("TOSS_ACCOUNT_SEQ")

    # ------------------------------------------------------------------ transport
    def _get_token(self) -> str:
        now = time.time()
        if self._token and self._token[1] - 300 > now:
            return self._token[0]
        if self.token_path.exists():
            try:
                t = json.loads(self.token_path.read_text())
                if t.get("client_id") == self.cid and t["expires_at"] - 300 > now:
                    self._token = (t["access_token"], t["expires_at"])
                    return self._token[0]
            except Exception:
                pass
        r = self.s.post(BASE + "/oauth2/token", timeout=30,
                        data={"grant_type": "client_credentials", "client_id": self.cid, "client_secret": self.secret})
        if r.status_code != 200:
            try:
                e = r.json()
            except Exception:
                e = {"error": r.text[:200]}
            raise TossError(f"token request failed ({r.status_code}): {e.get('error')} {e.get('error_description', '')}")
        j = r.json()
        self._token = (j["access_token"], now + int(j.get("expires_in", 3600)))
        self.token_path.parent.mkdir(parents=True, exist_ok=True)
        self.token_path.write_text(json.dumps({"client_id": self.cid, "access_token": self._token[0],
                                               "expires_at": self._token[1]}))
        try:
            os.chmod(self.token_path, 0o600)
        except Exception:
            pass
        return self._token[0]

    def _req(self, method: str, path: str, account: bool = True, params=None, body=None, retries: int = 4):
        for attempt in range(retries):
            h = {"Authorization": f"Bearer {self._get_token()}", "Accept": "application/json"}
            if account:
                h["X-Tossinvest-Account"] = str(self.account_seq())
            r = self.s.request(method, BASE + path, params=params, json=body, headers=h, timeout=30)
            if r.status_code == 429 and attempt < retries - 1:
                time.sleep(2 ** attempt + 1)
                continue
            if r.status_code == 401 and attempt == 0:
                self._token = None
                if self.token_path.exists():
                    self.token_path.unlink()
                continue
            try:
                j = r.json()
            except Exception:
                raise TossError(f"{method} {path} -> {r.status_code}: {r.text[:200]}")
            if r.status_code >= 400 or "error" in j:
                e = j.get("error") or {}
                hint = (" | 403: check that this computer's public IP is registered under Open API > allowed IPs "
                        "in Toss Securities (WTS), and that the key is active") if r.status_code == 403 else ""
                raise TossError(f"{method} {path} -> {r.status_code} {e.get('code')}: {e.get('message')} "
                                f"(requestId {e.get('requestId')}) {e.get('data') or ''}{hint}")
            return j.get("result")
        raise TossError(f"{method} {path}: rate limited")

    # ------------------------------------------------------------------ account
    def account_seq(self) -> int:
        if self._account is None:
            accts = self._req("GET", "/api/v1/accounts", account=False) or []
            brokerage = [a for a in accts if a.get("accountType") == "BROKERAGE"]
            if not brokerage:
                raise TossError("no BROKERAGE account returned by /api/v1/accounts")
            self._account = brokerage[0]["accountSeq"]
        return int(self._account)

    def holdings(self) -> list[dict]:
        res = self._req("GET", "/api/v1/holdings") or {}
        return res.get("items", [])

    def positions(self) -> dict[str, float]:
        return {h["symbol"]: float(h["quantity"]) for h in self.holdings() if h.get("currency") == "USD"}

    def buying_power_usd(self) -> float:
        res = self._req("GET", "/api/v1/buying-power", params={"currency": "USD"}) or {}
        return float(res.get("cashBuyingPower", 0) or 0)

    def account(self) -> dict:
        items = self.holdings()
        us = [h for h in items if h.get("currency") == "USD"]
        mv = sum(float(h["quantity"]) * float(h["lastPrice"]) for h in us)
        cash = self.buying_power_usd()
        return dict(equity=mv + cash, cash=cash, buying_power=cash, status="ok", blocked=False, us_positions=len(us))

    def commission_rate(self, market: str = "US") -> float | None:
        """The account's actual trading commission rate for a market (e.g. 0.0025 = 0.25%)."""
        for c in self._req("GET", "/api/v1/commissions") or []:
            if c.get("marketCountry") == market:
                return float(c["commissionRate"])
        return None

    # ------------------------------------------------------------------ market info
    def prices(self, symbols: list[str]) -> dict[str, float]:
        out = {}
        for i in range(0, len(symbols), 200):
            res = self._req("GET", "/api/v1/prices", account=False, params={"symbols": ",".join(symbols[i:i + 200])})
            for p in res or []:
                out[p["symbol"]] = float(p["lastPrice"])
        return out

    def instrument_meta(self, symbols: list[str]) -> dict[str, dict]:
        out = {}
        for i in range(0, len(symbols), 200):
            res = self._req("GET", "/api/v1/stocks", account=False, params={"symbols": ",".join(symbols[i:i + 200])})
            for m in res or []:
                out[m["symbol"]] = m
        return out

    def warnings(self, symbol: str) -> list[dict]:
        return self._req("GET", f"/api/v1/stocks/{symbol}/warnings", account=False) or []

    def regular_session(self) -> tuple[datetime, datetime] | None:
        """Today's US regular session (start, end) as aware datetimes, or None if closed today."""
        res = self._req("GET", "/api/v1/market-calendar/US", account=False) or {}
        reg = (res.get("today") or {}).get("regularMarket")
        if not reg:
            return None
        return datetime.fromisoformat(reg["startTime"]), datetime.fromisoformat(reg["endTime"])

    def sessions(self) -> list[tuple[str, datetime, datetime]]:
        """All US sessions (name, start, end) for the previous, current and next business day (Toss calendar)."""
        res = self._req("GET", "/api/v1/market-calendar/US", account=False) or {}
        out = []
        for day in ("previousBusinessDay", "today", "nextBusinessDay"):
            for name in ("dayMarket", "preMarket", "regularMarket", "afterMarket"):
                sess = (res.get(day) or {}).get(name)
                if sess:
                    out.append((name, datetime.fromisoformat(sess["startTime"]), datetime.fromisoformat(sess["endTime"])))
        return out

    def market_is_open(self) -> bool:
        s = self.regular_session()
        now = datetime.now(KST)
        return bool(s and s[0] <= now <= s[1])

    def quote(self, symbol: str) -> dict:
        """Best bid / ask (order book) and last price."""
        ob = self._req("GET", "/api/v1/orderbook", account=False, params={"symbol": symbol}) or {}
        bid = float(ob["bids"][0]["price"]) if ob.get("bids") else None
        ask = float(ob["asks"][0]["price"]) if ob.get("asks") else None
        last = self.prices([symbol]).get(symbol)
        return {"bid": bid, "ask": ask, "last": last}

    def trades(self, symbol: str, count: int = 50) -> list[dict]:
        """Most recent prints (ticks), newest first: [{price, volume, time}] (every Toss session)."""
        res = self._req("GET", "/api/v1/trades", account=False, params={"symbol": symbol, "count": min(count, 50)}) or []
        return [dict(price=float(x["price"]), volume=float(x["volume"]), time=x["timestamp"]) for x in res]

    def daily_closes(self, symbol: str, count: int = 210) -> list[tuple[str, float]]:
        """[(date, close)] oldest first, adjusted (for the 200-day level and the previous close)."""
        res = self._req("GET", "/api/v1/candles", account=False,
                        params={"symbol": symbol, "interval": "1d", "count": min(count, 200), "adjusted": "true"}) or {}
        items = res.get("candles") or res.get("items") or (res if isinstance(res, list) else [])
        return [(c["timestamp"][:10], float(c["closePrice"])) for c in reversed(items)]

    @staticmethod
    def us_price(p: float) -> str:
        """US price grid per spec: < $1 -> 4 decimals, >= $1 -> 2 decimals (truncated)."""
        q = Decimal("0.0001") if p < 1 else Decimal("0.01")
        return str(Decimal(str(p)).quantize(q, rounding=ROUND_DOWN))

    def place_limit(self, symbol: str, side: str, qty: int, price: float, client_id: str) -> str:
        body = {"clientOrderId": client_id[:36], "symbol": symbol, "side": side.upper(), "orderType": "LIMIT",
                "timeInForce": "DAY", "quantity": str(int(qty)), "price": self.us_price(price)}
        return self._req("POST", "/api/v1/orders", body=body)["orderId"]

    def place_amount_buy(self, symbol: str, amount: float, client_id: str) -> str:
        amt = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
        body = {"clientOrderId": client_id[:36], "symbol": symbol, "side": "BUY", "orderType": "MARKET",
                "orderAmount": str(amt)}
        return self._req("POST", "/api/v1/orders", body=body)["orderId"]

    def place_market_sell(self, symbol: str, qty: float, client_id: str) -> str:
        q = Decimal(str(qty)).quantize(Decimal("0.000001"), rounding=ROUND_DOWN)
        body = {"clientOrderId": client_id[:36], "symbol": symbol, "side": "SELL", "orderType": "MARKET",
                "quantity": str(q)}
        return self._req("POST", "/api/v1/orders", body=body)["orderId"]

    def modify_price(self, order_id: str, price: float) -> str:
        """US orders: price-only modification (spec). Returns the (possibly new) order id."""
        res = self._req("POST", f"/api/v1/orders/{order_id}/modify",
                        body={"orderType": "LIMIT", "price": self.us_price(price)})
        return (res or {}).get("orderId", order_id)

    def cancel(self, order_id: str) -> None:
        self._req("POST", f"/api/v1/orders/{order_id}/cancel", body={})

    # ------------------------------------------------------------------ orders
    @staticmethod
    def _client_id(order: Order, day: str) -> str:
        cid = f"qts-{day}-{order.ticker}-{order.side}".replace(".", "_")
        return cid[:36]

    def submit(self, order: Order, time_in_force: str = "DAY") -> dict:
        """BUY: amount-based market order (fractional, USD). SELL: quantity-based market order (fractional ok)."""
        day = datetime.now(KST).strftime("%Y%m%d")
        body = {"clientOrderId": self._client_id(order, day), "symbol": order.ticker,
                "side": "BUY" if order.qty > 0 else "SELL", "orderType": "MARKET"}
        if order.qty > 0:
            amt = Decimal(str(order.qty * order.est_price)).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
            body["orderAmount"] = str(amt)
        else:
            q = Decimal(str(abs(order.qty))).quantize(Decimal("0.000001"), rounding=ROUND_DOWN)
            body["quantity"] = str(q)
        res = self._req("POST", "/api/v1/orders", body=body)
        return {"orderId": res.get("orderId"), "clientOrderId": res.get("clientOrderId"), "request": body,
                "status": "SUBMITTED"}

    def order(self, order_id: str) -> dict:
        return self._req("GET", f"/api/v1/orders/{order_id}")

    def open_orders(self) -> list[dict]:
        res = self._req("GET", "/api/v1/orders", params={"status": "OPEN"}) or {}
        return res.get("orders", [])

    def cancel_all(self) -> None:
        for o in self.open_orders():
            self._req("POST", f"/api/v1/orders/{o['orderId']}/cancel", body={})
