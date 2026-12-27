import dataclasses

import numpy as np
import pandas as pd
import pytest

from qts.engine import Context, Engine
from qts.strategies import registry
from qts.strategies.macro_letf import MacroTrendLETF, MacroTrendParams
from tests.conftest import _panel


def _md(md, drift):
    n = len(md.stocks.close)
    ex = _panel(["TQQQ", "TMF", "UGL", "SOXL", "QLD"], n, 9, vol=0.03)
    ex = dataclasses.replace(ex, **{f: getattr(ex, f).set_axis(md.stocks.close.index) for f in ex.FIELDS})
    b = md.bonds
    c = b.close.copy()
    c["QQQ"] = 100 * np.exp(drift * np.arange(n))
    c["TLT"] = 100.0
    b = dataclasses.replace(b, close=c, raw_close=c, open=c, raw_open=c, high=c, low=c,
                            volume=pd.DataFrame(1e7, index=c.index, columns=c.columns),
                            dividends=c * 0, splits=c * 0)
    return dataclasses.replace(md, bonds=b, extra=ex)


def test_trend_up_holds_vol_sized_tqqq(synth_md):
    ctx = Context.build(_md(synth_md, 0.001))
    s = registry.get("macro_trend_tqqq").bind(ctx, "walkforward", first_test_pos=400)
    d = ctx.dates[500]
    info = s.decide(d, 1e5, 1e5, pd.Series(dtype=float), "test")
    w = info["targets"]["TQQQ"]
    assert w == pytest.approx(min(1.0, 0.45 / max(float(s.vol.at[d, "TQQQ"]), 0.05)), rel=1e-6)
    assert sum(info["targets"].values()) == pytest.approx(1.0)          # rest in SHY: never above 100%


def test_trend_down_goes_to_cash_and_stagflation_halves(synth_md):
    ctx = Context.build(_md(synth_md, -0.001))
    s = registry.get("macro_trend_tqqq").bind(ctx, "walkforward", first_test_pos=400)
    d = ctx.dates[500]
    assert s.decide(d, 1e5, 1e5, pd.Series(dtype=float), "t")["targets"] == {"SHY": 1.0}
    up = MacroTrendLETF("x", MacroTrendParams()).bind(Context.build(_md(synth_md, 0.001)), "walkforward",
                                                       first_test_pos=400)
    up.regime[:] = "stagflation"
    full = min(1.0, 0.45 / max(float(up.vol.at[d, "TQQQ"]), 0.05))
    assert up.decide(d, 1e5, 1e5, pd.Series(dtype=float), "t")["targets"]["TQQQ"] == pytest.approx(0.5 * full)


def test_runs_in_engine_without_margin(synth_md):
    ctx = Context.build(_md(synth_md, 0.0005))
    s = registry.get("macro_trend_tqqq").bind(ctx, "walkforward", first_test_pos=400)
    eng = Engine(ctx, s)
    for d in ctx.dates[400:600]:
        eng.step(d)
    navs = np.array([r["nav"] for r in eng.ledger])
    assert np.isfinite(navs).all() and min(r["cash"] for r in eng.ledger) > -0.02 * navs.max()


def test_policy_allows_products():
    from qts.brokers.policy import POLICIES
    pol = POLICIES["kr_retail_leveraged_index"]
    for t in ("TQQQ", "TMF", "UGL"):
        assert pol.check_buy(t)[0], t
    assert not POLICIES["kr_retail_basic"].check_buy("TQQQ")[0]


def test_fixed_mix_combines_sleeves(synth_md):
    from qts.strategies.mix import FixedMixStrategy, MixParams
    ctx = Context.build(_md(synth_md, 0.001))
    a = registry.get("macro_trend_tqqq")
    b = registry.get("macro_trend_tqqq")
    m = FixedMixStrategy("m", [("a", a), ("b", b)], MixParams(weights=(0.3, 0.7))).bind(ctx, "walkforward",
                                                                                        first_test_pos=400)
    d = ctx.dates[500]
    info = m.decide(d, 1e5, 1e5, pd.Series(dtype=float), "t")
    single = a.decide(d, 1e5, 1e5, pd.Series(dtype=float), "t")["targets"]
    assert info["alloc"] == {"a": 0.3, "b": 0.7}
    for t, w in single.items():
        assert info["targets"][t] == pytest.approx(w)                  # 0.3 x w + 0.7 x w
    assert sum(info["targets"].values()) == pytest.approx(1.0)


def test_v8_registered():
    for n in ("v8_mix_stocks_tqqq", "v8_mix_lev150_tqqq", "v8_deep_ens_220_fee"):
        assert registry.get(n).fingerprint()


def test_vix_variant_ignores_nfci_and_follows_the_vix(synth_md, monkeypatch):
    from qts.macro_letf import data as D
    from qts.strategies import macro_letf as S
    md = _md(synth_md, 0.001)
    dates = md.stocks.close.index
    days = pd.date_range(dates[0] - pd.Timedelta(days=800), dates[-1])
    n = np.arange(len(days))
    m = pd.DataFrame({k: 2.0 for k in ("T10Y3M", "DGS10", "DGS2", "DFII10", "T10YIE", "DFF", "UNRATE", "INDPRO",
                                       "PERMIT")}, index=days)
    m["BAA10Y"] = 2 - n * 1e-4                                   # credit improving: one growth vote
    m["ICSA"] = 200 * np.exp(n * 1e-3)                           # claims rising, curve flat: no votes
    m["CPIAUCSL"] = 200 * np.exp(n * 5e-5 + n ** 2 * 1e-8)       # inflation accelerating
    monkeypatch.delenv("QTS_OFFLINE", raising=False)
    monkeypatch.setattr(D, "macro", lambda *a: m)                # no NFCI column at all
    up, down = (pd.Series(np.linspace(a, b, len(dates)), index=dates) for a, b in ((10, 40), (40, 10)))
    assert S.regime_series(dates, down).iloc[-1] == "reflation"  # falling VIX is the second growth vote
    assert S.regime_series(dates, up).iloc[-1] == "stagflation"
    assert (S.regime_series(dates) == "unknown").all()           # the original needs the NFCI

    c = md.context.close.copy()
    c["^VIX"] = up
    s = registry.get("macro_trend_tqqq_vix").bind(
        Context.build(dataclasses.replace(md, context=dataclasses.replace(md.context, close=c))), "walkforward",
        first_test_pos=400)
    pd.testing.assert_series_equal(s.regime, S.regime_series(dates, up), check_names=False)
    assert "stagflation: half size" in s.decide(dates[-1], 1e5, 1e5, pd.Series(dtype=float), "t")["why"]
