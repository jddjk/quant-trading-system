import json

import pytest

from qts.brokers import sync
from qts.brokers.base import Broker, Order


class FakeBroker(Broker):
    name = "fake"

    def __init__(self, live=False):
        self.live = live
        self.sent = []
        self.pos = {"AAPL": 10, "XOM": 5}

    def account(self):
        return dict(equity=10_000.0, cash=2_000.0, buying_power=2_000.0)

    def positions(self):
        return dict(self.pos)

    def submit(self, order, time_in_force="opg"):
        self.sent.append((order, time_in_force))
        return {"status": "accepted"}

    def open_orders(self):
        return []

    def cancel_all(self):
        pass

    def market_is_open(self):
        return False


def test_plan_orders_whole_shares_sells_first():
    orders, warns = sync.plan_orders({"AAPL": 0.1, "MSFT": 0.1}, {"AAPL": 10, "XOM": 5}, 10_000,
                                     {"AAPL": 200.0, "MSFT": 400.0, "XOM": 100.0})
    d = {o.ticker: o.qty for o in orders}
    assert d == {"AAPL": -5, "XOM": -5, "MSFT": 2}
    assert [o.qty < 0 for o in orders] == [True, True, False]


def test_limits_block_large_orders():
    errs = sync.check_limits([Order("NVDA", 100, 200.0)], 10_000, escalation=False)
    assert errs and "exceeds" in errs[0]


TARGETS = {"targets": {"AAPL": 0.1, "MSFT": 0.1}, "decided": "2026-11-06", "reason": "scheduled",
           "last_processed": "2026-11-06"}


def test_dry_run_sends_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(sync, "LOG_DIR", tmp_path / "log")
    monkeypatch.setattr(sync, "last_prices", lambda t: {"AAPL": 200.0, "MSFT": 400.0, "XOM": 100.0})
    monkeypatch.setattr(sync, "load_targets", lambda s: dict(TARGETS))
    b = FakeBroker()
    sync.cli("sync", "s1", "fake", execute=False, broker=b)
    assert b.sent == []
    sync.cli("sync", "s1", "fake", execute=True, broker=b)
    assert len(b.sent) == 3 and b.sent[0][1] == "opg"


def test_load_targets_reads_paper_state(tmp_path):
    d = tmp_path / "s1"
    d.mkdir()
    (d / "state.json").write_text(json.dumps({"meta": {"last_processed": "2026-11-06"},
                                              "engine": {"pending": {"targets": {"AAPL": 0.1},
                                                                     "decided": "2026-11-06", "reason": "x"}}}))
    t = sync.load_targets("s1", paper_dir=tmp_path)
    assert t["targets"] == {"AAPL": 0.1} and t["decided"] == t["last_processed"]


def test_live_requires_env(monkeypatch):
    monkeypatch.delenv("QTS_ALLOW_LIVE", raising=False)
    with pytest.raises(SystemExit):
        sync.cli("sync", "s1", "fake", live=True, execute=True, broker=FakeBroker(live=True))


def test_kill_switch(tmp_path, monkeypatch):
    monkeypatch.setattr(sync, "ROOT", tmp_path)
    monkeypatch.setattr(sync, "LOG_DIR", tmp_path / "log")
    (tmp_path / "KILL_SWITCH").write_text("stop")
    monkeypatch.setattr(sync, "last_prices", lambda t: {"AAPL": 200.0, "MSFT": 400.0, "XOM": 100.0})
    monkeypatch.setattr(sync, "load_targets", lambda s: {"targets": {"AAPL": 0.1}, "decided": "d", "reason": "",
                                                         "last_processed": "d"})
    b = FakeBroker()
    with pytest.raises(SystemExit):
        sync.cli("sync", "s1", "fake", execute=True, broker=b)
    assert b.sent == []
