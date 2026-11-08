import dataclasses

import numpy as np

from qts.engine import Context, Engine
from qts.letf import LETF_LEVERAGE
from qts.strategies import registry
from tests.conftest import _panel


def _md_with_letf(md, trend=0.0008):
    ex = _panel(["TQQQ", "SOXL", "UGL", "QLD", "TMF"], len(md.stocks.close), 9, vol=0.03)
    ex = dataclasses.replace(ex, **{f: getattr(ex, f).set_axis(md.stocks.close.index) for f in ex.FIELDS})
    return dataclasses.replace(md, extra=ex)


def test_sleeve_never_overallocates_capital(synth_md):
    md = _md_with_letf(synth_md)
    ctx = Context.build(md)
    for name in ("v4_risk1_130", "v4_risk2_220", "v4_risk3_300"):
        s = registry.get(name).bind(ctx, "walkforward", first_test_pos=520)
        lp = s.lp
        for d in ctx.dates[520:690:10]:
            sl = s.sleeve(d)
            assert sum(sl.values()) <= 1 + 1e-9                       # capital within the sleeve
            gross = sum(w * LETF_LEVERAGE[t] for t, w in sl.items())
            assert gross <= lp.leverage + 1e-9                        # exposure within the tier's cap
            assert all(w <= lp.max_theme + 1e-9 for w in sl.values())


def test_tier_runs_and_cash_stays_near_zero_or_positive(synth_md):
    md = _md_with_letf(synth_md)
    ctx = Context.build(md)
    s = registry.get("v4_risk2_220").bind(ctx, "walkforward", first_test_pos=520)
    eng = Engine(ctx, s)
    for d in ctx.dates[520:640]:
        eng.step(d)
    navs = np.array([r["nav"] for r in eng.ledger])
    assert np.isfinite(navs).all() and navs.min() > 0
    assert min(r["cash"] for r in eng.ledger) > -0.02 * navs.max()      # no hidden margin borrowing


def test_downtrend_sends_sleeve_to_tbills(synth_md):
    md = _md_with_letf(synth_md)
    ex = md.extra
    decay = np.exp(-0.002 * np.arange(len(ex.close)))[:, None] * ex.close.iloc[0].values[None, :]
    falling = ex.close.copy()
    falling.loc[:, :] = decay
    ex = dataclasses.replace(ex, close=falling, raw_close=falling)
    ctx = Context.build(dataclasses.replace(md, extra=ex))
    s = registry.get("v4_risk3_300").bind(ctx, "walkforward", first_test_pos=520)
    info = s.decide(ctx.dates[600], 100_000, 100_000, ctx.rets.iloc[0] * 0, "test")
    assert info["targets"] == {"SHY": 1.0}
