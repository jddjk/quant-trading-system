"""Forward record of the macro stacker and the dashboard's comparison helpers."""
import numpy as np
import pandas as pd
import pytest

from qts.gmacro import forward_stack as FS


def _w(assets, top):
    w = pd.Series(0.0, index=assets)
    w[top] = 1.0
    return w


def test_targets_are_append_only(tmp_path):
    assets = ["SPY", "IEF", "SHY"]
    p = tmp_path / "targets.csv"
    d0, d1 = pd.Timestamp("2027-01-04"), pd.Timestamp("2027-01-05")
    w0 = {b: _w(assets, "SPY") for b in FS.BOOKS}
    assert FS.append_targets(p, d0, w0)
    assert not FS.append_targets(p, d0, {b: _w(assets, "IEF") for b in FS.BOOKS})   # same day: kept as recorded
    assert FS.append_targets(p, d1, {b: _w(assets, "IEF") for b in FS.BOOKS})
    rec = pd.read_csv(p, parse_dates=["date"])
    assert len(rec) == 2 * len(FS.BOOKS)
    assert (rec[rec.date == d0]["SPY"] == 1.0).all() and (rec[rec.date == d1]["IEF"] == 1.0).all()


def test_books_trade_on_schedule_with_latest_record():
    dates = pd.bdate_range("2027-01-04", periods=130)
    assets = ["SPY", "IEF", "SHY"]
    rows = []
    for d, top in ((dates[0], "SPY"), (dates[30], "IEF"), (dates[70], "SHY")):
        rows += [dict(date=d, book=b, recorded_at="x", **_w(assets, top).to_dict()) for b in FS.BOOKS]
    tg = FS.book_targets(pd.DataFrame(rows), dates, assets)["leading"]
    assert list(tg.index) == [dates[0], dates[60], dates[120]]
    assert tg.loc[dates[0], "SPY"] == 1.0                  # first record
    assert tg.loc[dates[60], "IEF"] == 1.0                 # latest record on or before day 60 (day 30)
    assert tg.loc[dates[120], "SHY"] == 1.0
    assert set(FS.book_targets(pd.DataFrame(rows), dates, assets)) >= {"60/40 SPY/IEF", "SPY"}


def test_run_books_follows_recorded_weights():
    dates = pd.bdate_range("2027-01-04", periods=40)
    oo = pd.DataFrame({"SPY": 0.01, "IEF": 0.0, "SHY": 0.0}, index=dates)
    rec = pd.DataFrame([dict(date=dates[0], book=b, recorded_at="x", SPY=1.0 if b == "leading" else 0.0,
                             IEF=0.0 if b == "leading" else 1.0, SHY=0.0) for b in FS.BOOKS])
    books = FS.run_books(rec, oo, pd.Series(0.0, index=dates))
    # filled at the next open, then +1% a day (less the cost of the first trade)
    assert books["leading"].iloc[-1] == pytest.approx((1 - FS_cost()) * 1.01 ** 39, rel=1e-9)
    assert books["risk parity"].iloc[-1] == pytest.approx(1 - FS_cost(), rel=1e-9)


def FS_cost():
    from qts.research.sim import TOSS_COST
    return TOSS_COST


def test_next_trade_countdown():
    dates = pd.bdate_range("2027-01-04", periods=200)
    assert FS.next_trade(dates, dates[0], dates[0]) == 0
    assert FS.next_trade(dates, dates[0], dates[1]) == 59
    assert FS.next_trade(dates, dates[0], dates[60]) == 0


def test_make_grid_end_anchor_scores_the_latest_day():
    from qts.gmacro import learners as L
    from qts.gmacro.data import MacroData
    idx = pd.bdate_range("2001-01-01", periods=1500)
    assets = ["SPY", "IEF", "GLD", "SHY"]
    rng = np.random.default_rng(1)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (len(idx), 4)), 0)), index=idx, columns=assets)
    md = MacroData(idx, px, px.copy(), {}, pd.Series(0.0, index=idx), assets=assets)
    Z = pd.DataFrame({"a": rng.normal(size=len(idx))}, index=idx)
    asg = {k: px * 0 for k in ("mom12_1", "mom3", "trend200", "rev5", "vol60")}
    g_end = L.make_grid(md, Z, asg, 20, anchor="end")
    g_start = L.make_grid(md, Z, asg, 20)
    assert g_end.dates[-1] == idx[-1]
    assert g_start.dates[0] == idx[idx >= "2003-01-01"][0]


def test_compare_helpers(tmp_path):
    from qts.gui import compare as C
    d = pd.bdate_range("2027-01-04", periods=30)
    for name, start, step in (("a", 0, 0.01), ("b", 10, -0.01)):
        acc = tmp_path / name
        acc.mkdir()
        (acc / "state.json").write_text("{}")
        nav = 100_000 * (1 + step) ** np.arange(30 - start)
        pd.DataFrame({"date": d[start:], "nav": nav}).to_csv(acc / "ledger.csv", index=False)
    assert C.accounts(tmp_path) == ["a", "b"]
    navs = C.load_navs(tmp_path, ["a", "b"])
    common = C.rebase(navs, d[10])
    assert common.iloc[0].tolist() == [1.0, 1.0] and common.index[0] == d[10]
    own = C.rebase(navs)
    assert own["b"].first_valid_index() == d[10] and own["b"].dropna().iloc[0] == 1.0
    spy = pd.Series(1.0, index=d)
    t = C.stats_table(navs, spy).set_index("account")
    assert t.loc["a", "ret"] == pytest.approx(1.01 ** 29 - 1) and t.loc["b", "ret"] < 0
    assert t.loc["a", "bench"] == 0.0 and t.loc["a", "excess"] == pytest.approx(t.loc["a", "ret"])
    assert list(t.index) == ["a", "b"]                     # sorted by return
    assert C.read_forward(tmp_path / "missing") == dict(signals=None, books=None, targets=None, report=None)


def test_quality_gate_refuses_missing_macro_data_and_stale_prices():
    d = pd.Timestamp("2027-01-05")
    good = dict(cov_leading=1.0, cov_all=0.95, w_trend=0.5, claims_yoy=0.3)
    assert FS.quality_problems(good, d, d) == []
    bad = dict(cov_leading=1 / 12, cov_all=0.3, claims_yoy=np.nan, sentiment=np.nan, w_trend=0.0)
    msgs = FS.quality_problems(bad, d, d)
    assert len(msgs) == 2 and "claims_yoy" in msgs[0] and "w_trend" not in msgs[0]
    assert "incomplete download" in FS.quality_problems(good, d, d + pd.Timedelta(days=1))[0]


def test_rows_recorded_during_a_data_outage_are_not_used(tmp_path):
    sig = pd.DataFrame({"date": pd.to_datetime(["2027-01-04", "2027-01-05", "2027-01-06"]),
                        "w_trend": [0.0, 0.4, 0.4], "score_top": ["", "", ""],
                        "a": [np.nan, 1.0, 1.0], "b": [np.nan, 0.5, np.nan], "c": [0.2, 0.1, 0.3], "d": [np.nan, 1, 1],
                        "cov_leading": [np.nan, np.nan, 0.75]})
    ok = FS.valid_dates(sig)
    assert ok == {pd.Timestamp("2027-01-05"), pd.Timestamp("2027-01-06")}   # first row: 1 of 4 signals
