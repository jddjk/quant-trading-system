import numpy as np
import pandas as pd

from qts.config import CFG
from qts.features.build import build_features
from qts.model.aci import ACIState
from qts.model.decile import predictive_quantile
from qts.portfolio.costs import trade_cost
from qts.portfolio.scoring import cvar_discrete
from qts.regime.bocpd import bocpd_short_run_prob
from qts.validation import cpcv_splits, walk_forward_schedule


def test_features_are_causal(synth_md):
    """Features at date t must not change when future data is removed."""
    X_full, _ = build_features(synth_md)
    t = synth_md.stocks.close.index[600]
    X_cut, _ = build_features(synth_md.upto(t))
    a = X_full.loc[t].sort_index()
    b = X_cut.loc[t].sort_index()
    # cross-sectional ranks are per-date, so equality must be exact up to float32
    pd.testing.assert_frame_equal(a, b, check_exact=False, atol=1e-5)


def test_walk_forward_is_purged():
    dates = pd.bdate_range("2015-01-01", periods=1500)
    for train_end, test_start, _ in walk_forward_schedule(dates, 800, 63, CFG.horizon, CFG.embargo):
        gap = dates.get_loc(test_start) - dates.get_loc(train_end)
        assert gap >= CFG.horizon + 1 + CFG.embargo


def test_cpcv_purges_and_embargoes():
    dates = pd.bdate_range("2015-01-01", periods=600)
    for train, test in cpcv_splits(dates, 6, 2, horizon=20, embargo=5):
        assert not (train & test).any()
        ti = np.where(test)[0]
        tr = np.where(train)[0]
        # no train sample whose 20d label would end inside a test block
        for i in tr:
            assert not test[i + 1:i + 21].any()


def test_cvar_is_true_tail_mean():
    q = np.array([[-0.10, -0.05, 0.0, 0.05, 0.10]])
    p = np.array([[0.1, 0.1, 0.3, 0.3, 0.2]])
    # worst 20% mass = 0.1 at -10% and 0.1 at -5% -> mean -7.5% -> CVaR 0.075
    assert np.isclose(cvar_discrete(q, p, 0.2)[0], 0.075)
    p2 = np.array([[0.05, 0.05, 0.4, 0.3, 0.2]])
    # 0.05@-10, 0.05@-5, 0.1@0 -> (-0.5-0.25)/0.2 = -3.75%
    assert np.isclose(cvar_discrete(q, p2, 0.2)[0], 0.0375)


def test_predictive_quantile_uniform():
    p = np.full((1, 10), 0.1)
    edges = np.linspace(-1, 1, 11)
    assert np.isclose(predictive_quantile(p, edges, 0.5)[0], 0.0)
    assert np.isclose(predictive_quantile(p, edges, 0.1)[0], -0.8)


def test_aci_widens_after_misses():
    s = ACIState()
    a0 = s.alpha
    s.update(1.0, 50)
    assert s.alpha < a0 and s.risk_multiplier() > 1.0


def test_bocpd_detects_variance_break():
    rng = np.random.default_rng(0)
    x = np.r_[rng.normal(0, 0.01, 400), rng.normal(0, 0.05, 100)]
    p = bocpd_short_run_prob(x)
    assert p[405:420].max() > 0.5
    assert p[100:390].mean() < 0.2


def test_costs_monotone():
    assert trade_cost(1e5, 1e8, 0.02) > trade_cost(1e4, 1e8, 0.02) > 0
    assert trade_cost(1e4, 1e7, 0.02) > trade_cost(1e4, 1e9, 0.02)


def test_features_causal_on_many_dates(synth_md):
    X_full, _ = build_features(synth_md)
    for i in (400, 452, 553, 699):
        t = synth_md.stocks.close.index[i]
        X_cut, _ = build_features(synth_md.upto(t))
        pd.testing.assert_frame_equal(X_full.loc[t].sort_index(), X_cut.loc[t].sort_index(),
                                      check_exact=False, atol=1e-5)


def test_regime_is_causal(synth_md):
    from qts.regime.engine import classify, regime_signals
    full = classify(regime_signals(synth_md))
    t = synth_md.stocks.close.index[650]
    cut = classify(regime_signals(synth_md.upto(t)))
    cols = ["vix", "term", "spy_200", "cp_prob", "maha", "sw1", "level"]
    pd.testing.assert_series_equal(full.loc[t, cols].astype(float), cut.loc[t, cols].astype(float),
                                   check_exact=False, atol=1e-8)
