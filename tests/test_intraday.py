import json
import math
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from qts import fees
from qts.brokers import live
from qts.intraday import monitor as M
from tests.test_full_mode import NOSLEEP, SmartFake, ok


def test_online_vol_recovers_true_volatility():
    rng = np.random.default_rng(1)
    v = M.OnlineVol(tau_s=4 * 3600, prior_ann=0.2)
    sig, p, t = 0.60, 100.0, 0.0
    for _ in range(20000):
        dt = rng.uniform(0.5, 3.0)
        t += dt
        p *= math.exp(sig * math.sqrt(dt / M.YEAR_S) * rng.standard_normal())
        v.update(t, p)
    assert v.ann == pytest.approx(sig, rel=0.15)


def test_flip_probability_behaves():
    secs = 3 * 3600
    far_above = M.flip_probability(110, 100, 0.2, secs, holding=True)
    near = M.flip_probability(100.2, 100, 0.2, secs, holding=True)
    assert far_above < 0.01 < near < 0.5
    assert M.flip_probability(99.8, 100, 0.2, secs, holding=False) == pytest.approx(
        1 - M.flip_probability(99.8, 100, 0.2, secs, holding=True))


def test_position_metrics():
    m = M.position_metrics("TQQQ", 10, 50.0, 55.0, 40.0, 0.60, 0.90, True, "goldilocks")
    assert m["pnl_today_pct"] == pytest.approx(50 / 55 - 1) and m["pnl_vs_avg"] == pytest.approx(100)
    h = 1 / 252
    assert m["var95_1d"] == pytest.approx(500 * (1.645 * 0.90 * math.sqrt(h) - 0.22 * h))   # uses the larger vol
    assert m["es95_1d"] > m["var95_1d"] > 0 and m["reward_risk"] > 0
    assert M.position_metrics("TQQQ", 10, 50, 55, 40, 0.6, 0.6, True, "stagflation")["mu_ann"] < 0


class TickFake(SmartFake):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.closes = [100.0] * 210

    def holdings(self):
        return [dict(symbol=t, quantity=q, currency="USD", averagePurchasePrice=90.0) for t, q in self.held.items()
                if q > 0]

    def daily_closes(self, sym, n):
        d0 = datetime(2026, 1, 1)
        return [((d0 + timedelta(days=i)).date().isoformat(), c) for i, c in enumerate(self.closes)]

    def trades(self, sym, n):
        now = datetime.now(timezone.utc)
        return [dict(price=self.price * (1 + 0.001 * (i % 2)), volume=1, time=(now - timedelta(seconds=i)).isoformat())
                for i in range(10)]


@pytest.fixture
def env(tmp_path, monkeypatch):
    for mod in (live, M):
        monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(live, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(live, "LOG_DIR", tmp_path / "log")
    monkeypatch.setattr(fees, "ROOT", tmp_path)
    monkeypatch.setattr(live, "MAX_ORDER_FRAC", 1.0)
    monkeypatch.setattr(live, "last_prices", lambda syms: {s: 100.0 for s in syms})
    monkeypatch.setattr(live, "current_session", lambda br, ext, edges_ok=False: ("regular", "t"))
    return tmp_path


def _arm(br):
    live.arm("fake", "s", None, "kr_retail_leveraged_index", "2099-01-01", confirm=lambda _: "s FULL", mode="full",
             broker=br)


def test_monitor_writes_state_and_breaker_blocks_rebuy(env, monkeypatch):
    br = TickFake(held={"TQQQ": 10}, cash=0.0, price=100.0)
    _arm(br)
    mon = M.Monitor("fake", lambda: "s", broker=br, sleeper=NOSLEEP)
    out = mon.step()
    assert out["positions"][0]["symbol"] == "TQQQ" and json.loads((env / "logs" / "intraday_state.json").read_text())
    assert out["breaker"] is None                               # breaker off by default
    fees.save_settings(breaker_pct=0.20)
    br.price = 75.0                                             # -25% vs previous close (100)
    out = mon.step()
    assert out["breaker"]["sold"] == ["TQQQ"] and br.held.get("TQQQ", 0) == pytest.approx(0)
    st = live.load_state("fake", "s")
    st["last_targets"], st["last_decision"] = {"TQQQ": 1.0}, "2026-11-06"
    live.save_state("fake", "s", st)
    br.cash = 750.0
    monkeypatch.setattr(live, "load_targets", lambda s: {"targets": None, "decided": None,
                                                         "last_processed": "2026-11-10", "reason": ""})
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    assert br.held.get("TQQQ", 0) == pytest.approx(0)          # not re-bought the same day
    assert mon.step()["breaker"] is None                        # fires once per symbol per day
