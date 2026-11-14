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
