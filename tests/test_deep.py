import numpy as np
import pytest

jax = pytest.importorskip("jax")

from qts.engine import Context                      # noqa: E402
from qts.model.deep import DeepData, DeepDecileModel, label_matrix  # noqa: E402


def test_deep_model_trains_predicts_and_roundtrips(synth_md, tmp_path):
    ctx = Context.build(synth_md)
    dd = DeepData(ctx.X, ctx.regime, ctx.dates)
    Y = label_matrix(dd, ctx.y)
    assert dd.xs.shape[:2] == (len(ctx.dates), len(dd.tickers)) and dd.mkt.shape[0] == len(ctx.dates)
    m = DeepDecileModel().fit(dd, Y, train_end_pos=600, start_pos=300, epochs=1)
    p = m.predict_day(dd, 650)
    assert p.shape == (len(dd.tickers), 10)
    assert np.allclose(p.sum(1), 1, atol=1e-4) and (p >= 0).all()
    m.save(tmp_path)
    m2 = DeepDecileModel.load(tmp_path, dd)
    assert np.allclose(m2.predict_day(dd, 650), p, atol=1e-6)


def test_deep_window_is_causal(synth_md):
    """The model input for day t must not change when later data is removed."""
    ctx_full = Context.build(synth_md)
    t = ctx_full.dates[600]
    ctx_cut = Context.build(synth_md.upto(t))
    a = DeepData(ctx_full.X, ctx_full.regime, ctx_full.dates).window(600)
    b = DeepData(ctx_cut.X, ctx_cut.regime, ctx_cut.dates).window(600)
    for x, y in zip(a, b):
        assert np.allclose(x, y, atol=1e-5)
