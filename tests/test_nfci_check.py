import numpy as np
import pandas as pd

from qts.macro_letf import nfci_check as N


def _macro(end="2020-12-31"):
    days = pd.date_range("2010-01-01", end)
    rng = np.random.default_rng(0)
    m = pd.DataFrame({c: 2 + np.cumsum(rng.normal(0, .02, len(days))) for c in
                      ("T10Y3M", "DGS10", "DGS2", "DFII10", "T10YIE", "DFF", "BAA10Y", "UNRATE", "INDPRO", "PERMIT")},
                     index=days)
    m["ICSA"] = 250 + 20 * np.sin(np.arange(len(days)) / 200)
    m["CPIAUCSL"] = 200 * np.exp(np.arange(len(days)) * 6e-5)
    fri = pd.date_range("2010-01-01", end, freq="W-FRI")
    s = pd.Series(np.cumsum(rng.normal(0, .05, len(fri))), index=fri)
    x = s.copy()
    x.index = x.index + pd.Timedelta(days=N.LAG)
    m["NFCI"] = x.reindex(days).ffill()
    return m, s


def test_change_matches_the_strategy_and_uses_only_released_weeks():
    m, s = _macro()
    c = N._change(s, m.index)
    live = m["NFCI"] - m["NFCI"].shift(91)
    pd.testing.assert_series_equal(c.dropna(), live.reindex(c.dropna().index), check_names=False, check_freq=False)
    t = pd.Timestamp("2018-06-01")
    cut = N._change(s[s.index + pd.Timedelta(days=N.LAG) <= t], m.index)
    assert cut[t] == c[t]                                   # nothing published after t matters at t
    assert N._change(s, m.index, N.LAG + 7)[t + pd.Timedelta(days=7)] == c[t]


def test_older_files_replace_todays_values_until_they_end(monkeypatch):
    m, s = _macro()
    v = pd.DataFrame({pd.Timestamp("2015-01-07"): -s[:"2015-01-02"], pd.Timestamp("2018-01-10"): s[:"2018-01-05"] * 3})
    monkeypatch.setattr(N, "vintages", lambda: v)
    c, o = N._change(s, m.index), N.older_files(s, m.index)
    assert np.isclose(o["2014-06-02"], -c["2014-06-02"]) and np.isclose(o["2016-06-01"], 3 * c["2016-06-01"])
    assert o["2019-06-03"] == c["2019-06-03"]


def test_regime_variants(monkeypatch):
    m, s = _macro()
    monkeypatch.setattr(N, "vintages", lambda: pd.DataFrame({pd.Timestamp("2018-01-10"): s[:"2018-01-05"]}))
    idx = pd.bdate_range("2012-01-02", "2020-12-31")
    R = N.regimes(m, idx, pd.Series(np.linspace(10, 30, len(idx)), index=idx))
    first = R["as published (today's file)"]
    assert (R["NFCI from older files"] == first).all()      # identical file, identical quadrants
    weak = lambda r: r.isin(["deflation", "stagflation"])   # noqa: E731
    # an extra vote can only add growth: 2 of 3 is the strictest rule, 1 of 3 the loosest
    assert (weak(R["no NFCI, 2 of 3 votes"]) >= weak(first)).all()
    assert (weak(first) >= weak(R["no NFCI, 1 of 3 votes"])).all()
    assert (R["macro off"] == "unknown").all()


def test_engine_table_gap():
    d = pd.bdate_range("2019-01-01", "2021-12-31")
    r = pd.DataFrame({"a": 0.001, "b": 0.0005}, index=d)
    t = N.engine_table(np.exp(r.cumsum()), pd.Series(0.0, index=d))
    assert np.isclose(t.loc["b", "published_minus_this"], 0.126) and np.isclose(t.loc["b", "same_without_2020q1"], 0.126)


def test_stored_vintages_show_the_february_2020_revision():
    v = N.vintages()
    c = (v - v.shift(13)).loc["2020-02-14"]
    assert c[pd.Timestamp("2021-03-24")] < 0 < c[pd.Timestamp("2023-11-29")]
