"""Value research: French-file parsing, causal timing rules and costs."""
import numpy as np
import pandas as pd
import pytest

from qts.research import value as V

TEXT = """Header text
  Value Weight Returns -- Monthly
,Lo 10,Hi 10
192607,   1.00,   2.00
192608,  -99.99,   3.00

  Equal Weight Returns -- Monthly
,Lo 10,Hi 10
192607,   5.00,   6.00
"""


def test_parse_section_reads_the_named_table_and_missing_values():
    vw = V.parse_section(TEXT, "Value Weight Returns -- Monthly")
    assert list(vw.columns) == ["Lo 10", "Hi 10"]
    assert vw.index[0] == pd.Period("1926-07", "M") and len(vw) == 2
    assert np.isnan(vw.iloc[1, 0]) and vw.iloc[1, 1] == 3.0
    assert V.parse_section(TEXT, "Equal Weight Returns -- Monthly").iloc[0, 1] == 6.0


def _idx(n=60):
    return pd.period_range("2000-01", periods=n, freq="M")


def test_trend_gate_uses_only_past_months():
    idx = _idx()
    x = pd.Series(0.02, index=idx)
    x.iloc[30:] = -0.05
    rf = pd.Series(0.0, index=idx)
    g = V.trend_gate(x, rf, months=10)
    assert np.isnan(g.iloc[9]) and g.iloc[10] == 1.0      # first gate after 10 full months, applied next month
    # month 30 is the first loss: the gate for month 30 was set from months 20..29 and is still on
    assert g.iloc[30] == 1.0
    assert g.iloc[40] == 0.0                              # after the trailing 10 months turned negative
    changed = x.copy()
    changed.iloc[45:] = 0.5                               # the future must not change earlier gates
    assert V.trend_gate(changed, rf).iloc[:46].equals(g.iloc[:46])


def test_timed_charges_switches_and_holds_alt():
    idx = _idx(4)
    x, rf = pd.Series(0.03, index=idx), pd.Series(0.001, index=idx)
    gate = pd.Series([1.0, 0.0, 0.0, 1.0], index=idx)
    r = V.timed(x, rf, gate)
    assert r.iloc[0] == pytest.approx(0.03)
    assert r.iloc[1] == pytest.approx(0.001 - 2 * V.COST)
    assert r.iloc[2] == pytest.approx(0.001)
    assert r.iloc[3] == pytest.approx(0.03 - 2 * V.COST)


def test_spread_gate_applies_from_july_of_the_formation_year():
    spread = pd.Series([1.0] * 15 + [0.5, 2.0], index=range(1980, 1997))
    idx = pd.period_range("1994-01", "1997-12", freq="M")
    g = V.spread_gate(spread, idx, min_years=15)
    assert g[pd.Period("1995-06", "M")] == 1.0            # 1994 formation (>= median of a flat history)
    assert g[pd.Period("1995-07", "M")] == 0.0            # 1995 formation: 0.5 below the median
    assert g[pd.Period("1996-06", "M")] == 0.0
    assert g[pd.Period("1996-07", "M")] == 1.0            # 1996: wide spread
    assert np.isnan(g[pd.Period("1997-07", "M")])         # no 1997 formation yet


def test_vol_target_uses_lagged_vol_and_pays_for_leverage():
    idx = _idx(80)
    rng = np.random.default_rng(0)
    x = pd.Series(rng.normal(0.005, 0.02, len(idx)), index=idx)
    rf = pd.Series(0.002, index=idx)
    r = V.vol_target(x, rf, target=0.15, lookback=36, cap=2.0)
    vol = x.rolling(36).std().shift(1) * np.sqrt(12)
    lev = (0.15 / vol).clip(upper=2.0)
    i = 50
    expect = lev.iloc[i] * x.iloc[i] - max(lev.iloc[i] - 1, 0) * (0.002 + 0.01 / 12) \
        + max(1 - lev.iloc[i], 0) * 0.002 - abs(lev.iloc[i] - lev.iloc[i - 1]) * V.COST
    assert r.iloc[i] == pytest.approx(expect)
    future = x.copy()
    future.iloc[60:] *= 5
    assert V.vol_target(future, rf).iloc[:60].equals(r.iloc[:60])      # month 60's own return changed


def test_stats_on_a_known_series():
    idx = _idx(24)
    x = pd.Series(0.01, index=idx)
    s = V.stats(x, pd.Series(0.0, index=idx), pd.Series(0.0, index=idx))
    assert s["cagr"] == pytest.approx(1.01 ** 12 - 1)
    assert s["mdd"] == 0.0 and s["vs_market_pa"] == pytest.approx(s["cagr"])
