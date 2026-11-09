import json

import pytest

from qts.brokers import live
from qts.brokers.base import Broker


class FakeLive(Broker):
    name, live, supports_fractional = "fake", True, True

    def __init__(self, held=None, cash=10_000.0):
        self.held = dict(held or {})
        self.cash = cash
        self.sent = []

    def account(self):
        return dict(equity=self.cash, cash=self.cash, buying_power=self.cash)

    def positions(self):
        return dict(self.held)

    def prices(self, syms):
        return {s: 100.0 for s in syms}

    def instrument_meta(self, syms):
        return {s: {"securityType": "STOCK", "isCommonShare": True, "status": "ACTIVE", "leverageFactor": None}
                for s in syms}

    def warnings(self, s):
        return [{"warningType": "INVESTMENT_RISK"}] if s == "WARN" else []

    def submit(self, o, time_in_force="DAY"):
        self.sent.append(o)
        self.held[o.ticker] = self.held.get(o.ticker, 0.0) + o.qty
        return {"orderId": None, "status": "ok"}

    def open_orders(self):
        return []

    def cancel_all(self):
        pass


@pytest.fixture(autouse=True)
def iso(tmp_path, monkeypatch):
    monkeypatch.setattr(live, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(live, "LOG_DIR", tmp_path / "log")
    monkeypatch.setattr(live, "ROOT", tmp_path)
    monkeypatch.setattr(live, "last_prices", lambda syms: {s: 100.0 for s in syms})
    monkeypatch.setattr(live, "MAX_ORDER_FRAC", 1.0)       # test weights are larger than the strategy's 10% cap
    monkeypatch.setattr(live, "load_targets", lambda s: {"targets": {"AAPL": 0.5, "MSFT": 0.3, "SHY": 0.2},
                                                         "decided": "2026-11-06", "last_processed": "2026-11-06",
                                                         "reason": "scheduled"})
    return tmp_path


ok = lambda: (True, "test")


def test_dry_run_and_arming_required():
    br = FakeLive(held={"TSLA": 3})                         # user's own holding
    p = live.sync("fake", "s", execute=False, budget=1000, broker=br)
    assert br.sent == [] and {o["ticker"] for o in p["orders"]} == {"AAPL", "MSFT"}   # SHY -> cash by policy
    with pytest.raises(SystemExit):
        live.sync("fake", "s", execute=True, budget=1000, broker=br, now_ok=ok)       # not armed


def test_armed_execution_managed_only_and_idempotent():
    br = FakeLive(held={"TSLA": 3})
    live.arm("fake", "s", 1000, "kr_retail_basic", "2099-01-01", confirm=lambda _: "s 1000")
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok)
    bought = {o.ticker: round(o.qty * o.est_price, 2) for o in br.sent}
    assert bought == {"AAPL": 500.0, "MSFT": 300.0}       # sized from the $1,000 sub-account
    assert br.held["TSLA"] == 3                            # never touched
    st = live.load_state("fake", "s")
    assert st["positions"] == {"AAPL": 5.0, "MSFT": 3.0} and st["cash"] == pytest.approx(200.0)
    n = len(br.sent)
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok)   # same decision again: nothing
    assert len(br.sent) == n


def test_kill_switch_and_session_window(iso):
    br = FakeLive()
    live.arm("fake", "s", 1000, "kr_retail_basic", "2099-01-01", confirm=lambda _: "s 1000")
    (iso / "KILL_SWITCH").write_text("stop")
    with pytest.raises(SystemExit):
        live.sync("fake", "s", execute=True, broker=br, now_ok=ok)
    (iso / "KILL_SWITCH").unlink()
    with pytest.raises(SystemExit):
        live.sync("fake", "s", execute=True, broker=br, now_ok=lambda: (False, "too early"))
    assert br.sent == []


def test_policy_blocks_warned_and_leveraged(monkeypatch):
    monkeypatch.setattr(live, "load_targets", lambda s: {"targets": {"AAPL": 0.4, "TQQQ": 0.3, "WARN": 0.3},
                                                         "decided": "d", "last_processed": "d", "reason": ""})
    p = live.sync("fake", "s", execute=False, budget=1000, broker=FakeLive())
    assert {o["ticker"] for o in p["orders"]} == {"AAPL"}
    assert any("TQQQ" in n and "leveraged" in n for n in p["notes"])


def test_price_sanity_blocks_buys(monkeypatch):
    monkeypatch.setattr(live, "last_prices", lambda syms: {s: (50.0 if s == "MSFT" else 100.0) for s in syms})
    p = live.sync("fake", "s", execute=False, budget=1000, broker=FakeLive())
    assert {o["ticker"] for o in p["orders"]} == {"AAPL"}


def test_liquidate_sells_only_managed():
    br = FakeLive(held={"TSLA": 3})
    live.arm("fake", "s", 1000, "kr_retail_basic", "2099-01-01", confirm=lambda _: "s 1000")
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok)
    br.sent.clear()
    live.liquidate("fake", "s", confirm=lambda _: "SELL ALL", broker=br, now_ok=ok)
    assert {o.ticker for o in br.sent} == {"AAPL", "MSFT"} and all(o.qty < 0 for o in br.sent)
    assert br.held["TSLA"] == 3 and live.load_state("fake", "s")["armed"] is None


def test_order_cap_blocks_oversized_buys(monkeypatch):
    monkeypatch.setattr(live, "MAX_ORDER_FRAC", 0.15)
    live.arm("fake", "s", 1000, "kr_retail_basic", "2099-01-01", confirm=lambda _: "s 1000")
    br = FakeLive()
    with pytest.raises(SystemExit):
        live.sync("fake", "s", execute=True, broker=br, now_ok=ok)
    assert br.sent == []
