"""Intraday news watch against a fake broker and fake news."""
from datetime import datetime, timezone

import pandas as pd
import pytest

from qts import fees, newswatch
from qts.brokers import live
from qts.paper import lookup
from tests.test_full_mode import NOSLEEP, SessFake, SmartFake, ok


@pytest.fixture
def env(tmp_path, monkeypatch):
    for mod in (live, lookup):
        monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(live, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(live, "LOG_DIR", tmp_path / "log")
    monkeypatch.setattr(fees, "ROOT", tmp_path)
    monkeypatch.setattr(live, "last_prices", lambda syms: {s: 100.0 for s in syms})
    monkeypatch.setattr(live, "MAX_ORDER_FRAC", 1.0)
    d = tmp_path / "previews" / "s"
    d.mkdir(parents=True)
    pd.DataFrame({"ticker": ["AMD", "NVDA", "AVGO"], "as_of_close": "2026-11-09", "rank": [1, 2, 3],
                  "p_top": [0.4, 0.3, 0.3], "p_bottom": [0.1, 0.1, 0.1], "mu": [0.01, 0.01, 0.005],
                  "sigma_h": [0.12, 0.12, 0.12], "would_hold_weight": [0.5, 0.5, 0.0]}).to_csv(d / "latest.csv", index=False)
    fees.save_settings(news_watch=True, news_weight=1.0, commission_rate=0.0025)
    return tmp_path


def _arm(br, **kw):
    live.arm("fake", "s", None, "kr_retail_basic", "2099-01-01", confirm=lambda _: "s FULL", mode="full", broker=br,
             **kw)
    st = live.load_state("fake", "s")
    st["last_targets"], st["last_decision"] = {"AMD": 0.5, "NVDA": 0.5}, "2026-11-06"
    live.save_state("fake", "s", st)


def src(headlines):
    now = datetime.now(timezone.utc).isoformat()
    return [("fake", lambda t, d: [dict(title=h, time=now) for h in headlines.get(t, [])])]


BAD = ["AMD misses estimates and cuts guidance", "AMD downgraded after fraud probe", "AMD plunges"]
GOOD = ["AVGO beats estimates, raises guidance", "AVGO upgraded; record revenue", "AVGO soars"]


def test_bad_news_cuts_holding_and_maintenance_keeps_cut(env, monkeypatch):
    br = SmartFake(held={"AMD": 50, "NVDA": 50}, cash=0.0)
    _arm(br)
    r = newswatch.watch("fake", "s", br, now_ok=ok, sleeper=NOSLEEP, sources=src({"AMD": BAD}),
                        ref_close={"AMD": 100.0, "NVDA": 100.0})
    assert r["acted"] and br.held["AMD"] == pytest.approx(25)
    monkeypatch.setattr(live, "load_targets", lambda s: {"targets": None, "decided": None,
                                                         "last_processed": "2026-11-10", "reason": ""})
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    assert br.held["AMD"] == pytest.approx(25, abs=0.5)         # not bought back by the daily maintenance
    again = newswatch.watch("fake", "s", br, now_ok=ok, sleeper=NOSLEEP, sources=src({"AMD": BAD}),
                            ref_close={"AMD": 100.0, "NVDA": 100.0})
    assert not again["acted"]                                   # same articles: already seen


def test_good_news_buys_candidate_with_spare_cash_only(env):
    br = SmartFake(held={"AMD": 45, "NVDA": 45}, cash=1000.0)
    _arm(br)
    r = newswatch.watch("fake", "s", br, now_ok=ok, sleeper=NOSLEEP, sources=src({"AVGO": GOOD}),
                        ref_close={t: 100.0 for t in ("AMD", "NVDA", "AVGO")})
    assert br.held.get("AVGO", 0) > 0 and br.held["AMD"] == 45 and br.cash >= 0
    br2 = SmartFake(held={"AMD": 50, "NVDA": 50}, cash=0.0)
    live.disarm("fake", "s")
    _arm(br2)
    live.save_state("fake", "s", dict(live.load_state("fake", "s"), news_seen={}))
    newswatch.watch("fake", "s", br2, now_ok=ok, sleeper=NOSLEEP, sources=src({"AVGO": GOOD}),
                    ref_close={t: 100.0 for t in ("AMD", "NVDA", "AVGO")})
    assert "AVGO" not in br2.held                               # no cash: never sells others to make room


def test_weight_zero_and_weak_news_do_nothing(env):
    br = SmartFake(held={"AMD": 50, "NVDA": 50}, cash=0.0)
    _arm(br)
    fees.save_settings(news_weight=0.0)
    r = newswatch.watch("fake", "s", br, now_ok=ok, sleeper=NOSLEEP, sources=src({"AMD": BAD}),
                        ref_close={"AMD": 100.0, "NVDA": 100.0})
    assert not r["acted"]
    fees.save_settings(news_weight=1.0)
    r = newswatch.watch("fake", "s", br, now_ok=ok, sleeper=NOSLEEP, sources=src({"NVDA": ["NVDA falls"]}),
                        ref_close={"AMD": 100.0, "NVDA": 100.0})
    assert not r["acted"]                                       # weak news: below the threshold / fee gate


def test_unexplained_jump_takes_profit(env):
    br = SmartFake(held={"AMD": 50, "NVDA": 50}, cash=0.0, price=100.0)
    _arm(br)
    br.price = 100.0
    r = newswatch.watch("fake", "s", br, now_ok=ok, sleeper=NOSLEEP, sources=src({}),
                        prices={"AMD": 130.0, "NVDA": 100.0, "AVGO": 100.0},
                        ref_close={"AMD": 100.0, "NVDA": 100.0, "AVGO": 100.0})
    assert any(o["ticker"] == "AMD" and o["qty"] < 0 for o in r["acted"])


def test_outside_session_waits_and_keeps_articles_unseen(env):
    br = SessFake("afterMarket", held={"AMD": 50, "NVDA": 50}, cash=0.0)
    _arm(br)                                                    # regular session only
    r = newswatch.watch("fake", "s", br, sleeper=NOSLEEP, sources=src({"AMD": BAD}),
                        ref_close={"AMD": 100.0, "NVDA": 100.0})
    assert not r["acted"] and r["pending"] == ["AMD"]
    br.now_session = "regularMarket"
    r = newswatch.watch("fake", "s", br, sleeper=NOSLEEP, sources=src({"AMD": BAD}),
                        ref_close={"AMD": 100.0, "NVDA": 100.0})
    assert r["acted"]                                           # acted at the next window
