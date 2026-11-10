"""v6 adaptive strategies, news sentiment and live controls."""
import dataclasses
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest

from qts import news
from qts.engine import Context, Engine
from qts.strategies import registry
from qts.strategies.adaptive import AdaptiveParams, AdaptiveStrategy
from tests.test_leveraged import _md_with_letf


def _lgbm(name, **kw):
    from qts.strategies.decile import DecileParams
    from qts.strategies.voltarget import VolTargetParams
    base = VolTargetParams(selection=DecileParams(use_regime=False, beta_cap=False, model_kind="lgbm"),
                           vol_target=False, lev_max=1.0, shock_cap=0.30, trend_filter=False)
    return AdaptiveStrategy(name, AdaptiveParams(base=base, **kw))


def _trend_md(md, drift):
    """Replace SPY/QQQ with a steady trend (drift per day) so the market state is known."""
    n = len(md.context.close)
    c = md.context.close.copy()
    for t in ("SPY", "QQQ"):
        c[t] = 100 * np.exp(drift * np.arange(n))
    c["^VIX"] = 15.0 if drift > 0 else 35.0
    c["^VIX3M"] = 18.0 if drift > 0 else 30.0
    return dataclasses.replace(md, context=dataclasses.replace(md.context, close=c, raw_close=c))


def test_registered_and_distinct():
    a, b = registry.get("v6_adaptive_100"), registry.get("v6_adaptive_lev150")
    assert a.fingerprint() != b.fingerprint()
    assert registry.get("v5_deep_100").fingerprint() != a.fingerprint()


def test_bull_uses_letf_slice_and_full_exposure(synth_md):
    md = _md_with_letf(_trend_md(synth_md, 0.001))
    ctx = Context.build(md)
    s = _lgbm("t", bull_gross=1.5).bind(ctx, "walkforward", first_test_pos=520)
    d = ctx.dates[650]
    assert s.states[d] in ("bull", "sideways")           # breadth from random stocks may cap at sideways
    s.states[:] = "bull"
    info = s.decide(d, 100_000, 100_000, ctx.rets.iloc[0] * 0, "test")
    tg = info["targets"]
    assert tg.get("TQQQ") == pytest.approx(0.25)
    assert sum(tg.values()) == pytest.approx(1.0, abs=1e-6)    # capital never above 100%: no margin
    assert info["exposure"] == pytest.approx(1.5, abs=0.01)


def test_bear_moves_to_tbills(synth_md):
    md = _md_with_letf(_trend_md(synth_md, -0.001))
    ctx = Context.build(md)
    s = _lgbm("t").bind(ctx, "walkforward", first_test_pos=520)
    d = ctx.dates[650]
    assert s.states[d] == "bear"
    tg = s.decide(d, 100_000, 100_000, ctx.rets.iloc[0] * 0, "test")["targets"]
    stocks = sum(w for t, w in tg.items() if t not in ("SHY", "TQQQ"))
    assert stocks <= 0.45 + 1e-6 and tg["SHY"] >= 0.55 - 1e-6 and "TQQQ" not in tg


def test_flow_tilt_bounded_and_runs(synth_md):
    md = _md_with_letf(synth_md)
    ctx = Context.build(md)
    s = _lgbm("t").bind(ctx, "walkforward", first_test_pos=520)
    assert s.flow.abs().max().max() <= 1.0 + 1e-9
    eng = Engine(ctx, s)
    for d in ctx.dates[520:600]:
        eng.step(d)
    navs = np.array([r["nav"] for r in eng.ledger])
    assert np.isfinite(navs).all() and navs.min() > 0
    assert min(r["cash"] for r in eng.ledger) > -0.02 * navs.max()


def test_state_needs_confirmation_days(synth_md):
    ctx = Context.build(_md_with_letf(synth_md))
    s = _lgbm("t", confirm_days=3).bind(ctx, "walkforward", first_test_pos=520)
    st, raw = s.states.values, s.raw_states.values
    changes = [i for i in range(1, len(st)) if st[i] != st[i - 1]]
    assert changes
    for i in changes:                                     # every non-crash switch: 3 agreeing raw days
        if st[i] == "bear" and bool(s.shock.iloc[i]):
            continue
        assert all(raw[j] == st[i] for j in range(i - 2, i + 1))


# ----------------------------------------------------------------------------- news
def test_lexicon_directions():
    assert news.lexicon_score("Nvidia beats estimates and raises guidance") > 0.5
    assert news.lexicon_score("Apple cuts guidance; analyst downgrade") < -0.5
    assert news.lexicon_score("Company did not beat estimates") < 0
    assert news.lexicon_score("Quarterly report scheduled") == 0
    assert news.lexicon_score("downgrade") < 0                       # 'upgrade' inside 'downgrade' not counted


def test_aggregate_decay_and_shrinkage():
    now = datetime(2026, 11, 10, 12, tzinfo=timezone.utc)
    one = [dict(title="Shares surge after FDA approval", time=(now - timedelta(hours=2)).isoformat())]
    a1 = news.aggregate(one, now)
    many = one * 1 + [dict(title=f"Analysts upgrade stock {i}", time=(now - timedelta(hours=5)).isoformat())
                      for i in range(3)]
    a4 = news.aggregate(many, now)
    assert 0 < a1["score"] < a4["score"] <= 1                          # one article is shrunk toward 0
    old = [dict(title="Company plunges on fraud probe", time=(now - timedelta(days=10)).isoformat())]
    assert news.aggregate(old, now)["n"] == 0                          # outside the window


def test_news_scores_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(news, "ROOT", tmp_path)
    calls = []
    now = datetime.now(timezone.utc).isoformat()

    def src(t, days):
        calls.append(t)
        return [dict(title=f"{t} misses estimates, cuts guidance", time=now),
                dict(title=f"{t} downgraded by analysts", time=now)]
    r = news.news_scores(["AAA", "BBB"], asof=pd.Timestamp("2026-11-09"), sources=[("fake", src)])
    assert r["AAA"]["score"] < -0.3 and r["AAA"]["n"] == 2
    news.news_scores(["AAA"], asof=pd.Timestamp("2026-11-09"), sources=[("fake", src)])
    assert calls == ["AAA", "BBB"]                                     # second call served from the cache
    assert (tmp_path / "news" / "2026-11-09.json").exists()


def test_news_tilts_scores_and_vetoes_new_buys(synth_md, monkeypatch):
    ctx = Context.build(_md_with_letf(synth_md))
    s = _lgbm("t").bind(ctx, "paper", first_test_pos=520)
    d = ctx.dates[-1]
    monkeypatch.setattr("qts.strategies.adaptive._date", type("D", (), {"today": staticmethod(lambda: d.date())}))
    bad = ctx.md.stocks.close.columns[0]
    fake = {t: dict(score=-0.8 if t == bad else 0.0, n=3 if t == bad else 0, headline="x") for t in ctx.md.stocks.close}
    monkeypatch.setattr("qts.news.news_scores", lambda tickers, asof=None: {t: fake[t] for t in tickers})
    sc = pd.DataFrame({"alpha": 0.01, "mu": 0.01, "sigma_h": 0.05}, index=list(ctx.md.stocks.close.columns))
    info = {}
    out = s.adjust_scores(d, sc, info)
    assert out.loc[bad, "alpha"] < -0.3 and info["news_veto"] == [bad]
    assert out.loc[bad, "news"] == pytest.approx(-0.8)


# ----------------------------------------------------------------------------- controls
@pytest.fixture
def live_iso(tmp_path, monkeypatch):
    from qts.brokers import live
    monkeypatch.setattr(live, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(live, "LOG_DIR", tmp_path / "log")
    monkeypatch.setattr(live, "ROOT", tmp_path)
    return live


class _B:
    name, live = "fake", True

    def positions(self):
        return {"KO": 3.0, "IREN": 1.0}


def test_one_full_strategy_per_broker_and_hold_list(live_iso):
    L = live_iso
    L.arm("fake", "a", None, "kr_retail_basic", "2099-01-01", confirm=lambda _: "a FULL", mode="full", broker=_B())
    with pytest.raises(SystemExit, match="already armed"):
        L.arm("fake", "b", None, "kr_retail_basic", "2099-01-01", confirm=lambda _: "b FULL", mode="full", broker=_B())
    L.arm("fake", "b", None, "kr_retail_basic", "2099-01-01", confirm=lambda _: "b FULL", mode="full", broker=_B(),
          replace_other=True)
    assert [n for n, _ in L.armed_strategies("fake")] == ["b"]
    assert L.set_exclude("fake", "b", ["ko", " iren", ""]) == ["IREN", "KO"]
    assert L.load_state("fake", "b")["armed"]["exclude"] == ["IREN", "KO"]


def test_autopilot_follows_armed_strategy(live_iso):
    from qts import autopilot
    L = live_iso
    assert autopilot.armed_strategy("fake", "v5_deep_100") == "v5_deep_100"
    L.arm("fake", "v6_adaptive_100", None, "kr_retail_basic", "2099-01-01",
          confirm=lambda _: "v6_adaptive_100 FULL", mode="full", broker=_B())
    assert autopilot.armed_strategy("fake", "v5_deep_100") == "v6_adaptive_100"
