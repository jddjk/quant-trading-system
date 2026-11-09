"""Toss adapter against a fake server that follows the official spec v1.2.28 response shapes."""
import json

import pytest

from qts.brokers.base import Order
from qts.brokers.toss import TossBroker, TossError


class Resp:
    def __init__(self, code, body):
        self.status_code, self._b = code, body
        self.text = json.dumps(body)

    def json(self):
        return self._b


class FakeToss:
    def __init__(self):
        self.calls, self.orders, self.tokens = [], [], 0

    def post(self, url, data=None, timeout=None):
        assert url.endswith("/oauth2/token") and data["grant_type"] == "client_credentials"
        self.tokens += 1
        return Resp(200, {"access_token": f"tok{self.tokens}", "token_type": "Bearer", "expires_in": 86400})

    def request(self, method, url, params=None, json=None, headers=None, timeout=None):
        path = url.split("tossinvest.com")[1]
        self.calls.append((method, path, params, json, dict(headers)))
        assert headers["Authorization"].startswith("Bearer tok")
        if path == "/api/v1/accounts":
            assert "X-Tossinvest-Account" not in headers
            return Resp(200, {"result": [{"accountNo": "1", "accountSeq": 7, "accountType": "BROKERAGE"}]})
        assert headers.get("X-Tossinvest-Account") == "7" or path.startswith(("/api/v1/prices", "/api/v1/stocks", "/api/v1/market"))
        if path == "/api/v1/holdings":
            return Resp(200, {"result": {"items": [
                {"symbol": "AAPL", "currency": "USD", "quantity": "1.5", "lastPrice": "200"},
                {"symbol": "005930", "currency": "KRW", "quantity": "10", "lastPrice": "70000"}]}})
        if path == "/api/v1/buying-power":
            assert params == {"currency": "USD"}
            return Resp(200, {"result": {"currency": "USD", "cashBuyingPower": "1000.50"}})
        if path == "/api/v1/prices":
            return Resp(200, {"result": [{"symbol": s, "lastPrice": "100", "currency": "USD"} for s in params["symbols"].split(",")]})
        if path == "/api/v1/orders" and method == "POST":
            self.orders.append(json)
            return Resp(200, {"result": {"orderId": f"o{len(self.orders)}", "clientOrderId": json.get("clientOrderId")}})
        if path.startswith("/api/v1/orders/o"):
            return Resp(200, {"result": {"orderId": path.split("/")[-1], "status": "FILLED",
                                         "execution": {"filledQuantity": "1", "filledAmount": "100"}}})
        if path == "/api/v1/market-calendar/US":
            return Resp(200, {"result": {"today": {"date": "2026-11-09", "regularMarket": {
                "startTime": "2026-11-09T23:30:00+09:00", "endTime": "2026-11-10T06:00:00+09:00"}}}})
        return Resp(404, {"error": {"requestId": "r", "code": "not-found", "message": "x"}})


@pytest.fixture
def toss(monkeypatch, tmp_path):
    monkeypatch.setenv("TOSS_CLIENT_ID", "tsck_test_x")
    monkeypatch.setenv("TOSS_CLIENT_SECRET", "tssk_test_y")
    monkeypatch.delenv("TOSS_ACCOUNT_SEQ", raising=False)
    fake = FakeToss()
    return TossBroker(session=fake, token_path=tmp_path / "tok.json"), fake


def test_requires_credentials(monkeypatch):
    monkeypatch.delenv("TOSS_CLIENT_ID", raising=False)
    with pytest.raises(TossError):
        TossBroker(session=FakeToss())


def test_account_positions_and_token_reuse(toss, tmp_path):
    br, fake = toss
    assert br.account_seq() == 7
    assert br.positions() == {"AAPL": 1.5}                    # KRW holdings ignored (US sub-account)
    a = br.account()
    assert a["cash"] == 1000.50 and a["equity"] == pytest.approx(1300.50)
    assert fake.tokens == 1                                    # one token, reused
    br2 = TossBroker(session=fake, token_path=tmp_path / "tok.json")
    br2.positions()
    assert fake.tokens == 1                                    # cached on disk across instances


def test_order_bodies_follow_spec(toss):
    br, fake = toss
    br.submit(Order("MSFT", 0.5, 400.0))                       # buy -> amount-based market order
    br.submit(Order("AAPL", -0.123456789, 200.0))              # sell -> fractional quantity market order
    b, s = fake.orders
    assert b["side"] == "BUY" and b["orderType"] == "MARKET" and b["orderAmount"] == "200.00" and "quantity" not in b
    assert s["side"] == "SELL" and s["quantity"] == "0.123456" and "orderAmount" not in s
    assert len(b["clientOrderId"]) <= 36 and b["clientOrderId"].startswith("qts-")


def test_errors_are_raised(toss):
    br, _ = toss
    with pytest.raises(TossError):
        br._req("GET", "/api/v1/unknown")
