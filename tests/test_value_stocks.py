"""Stock-level value research: point-in-time facts, split handling, flags, events, the whole pipeline."""
import numpy as np
import pandas as pd

from qts.research import stock_data as SD
from qts.research import value_stocks as V


def _facts(cik, fy, filed, vals, prev_filed=None):
    """Annual 10-K facts of one company for fiscal year `fy` (calendar)."""
    rows = []
    end, start = pd.Timestamp(f"{fy}-12-31"), pd.Timestamp(f"{fy}-01-01")
    for item, v in vals.items():
        flow = item in SD.FLOWS
        rows.append((cik, item, end, start if flow else pd.NaT, pd.Timestamp(filed), "10-K", float(v)))
    return rows


BASE = dict(revenue=1000, gross_profit=400, op_income=150, net_income=100, interest=10, cfo=140, capex=40,
            dna=30, assets=1000, cur_assets=400, cur_liab=200, liabilities=500, equity=500, cash=100,
            lt_debt=200, retained=300, receivables=100, ppe=300, sga=150, shares_wavg=100)


def _company(cik, good=True, years=range(2010, 2026), shares=100.0):
    rows = []
    for k, fy in enumerate(years):
        g = 1.05 ** k if good else 0.9 ** k
        v = {i: x * g for i, x in BASE.items()}
        v["shares_wavg"] = shares
        if not good:
            v["cfo"] = v["net_income"] * 0.2                    # profits not backed by cash
            v["op_income"] = 5.0
            v["lt_debt"] = 200 * 1.2 ** k
            v["shares_wavg"] = shares * 1.2 ** k                 # dilution
        rows += _facts(cik, fy, f"{fy + 1}-02-25", v)
        rows.append((cik, "shares", pd.Timestamp(f"{fy + 1}-02-01"), pd.NaT, pd.Timestamp(f"{fy + 1}-02-25"),
                     "10-K", v["shares_wavg"]))
        rows.append((cik, "float", pd.Timestamp(f"{fy}-06-30"), pd.NaT, pd.Timestamp(f"{fy + 1}-02-25"),
                     "10-K", 400e6 if good else 300e6))
    return rows


def _facts_df(rows):
    return pd.DataFrame(rows, columns=["cik", "item", "end", "start", "filed", "form", "val"])


def test_events_ignore_merger_delistings():
    ev = SD.events_from_filings(1, ["8-K", "8-K", "8-K", "NT 10-K", "10-K"],
                                ["2020-01-02", "2020-02-03", "2020-03-04", "2020-04-05", "2020-05-06"],
                                ["2.01,3.01,5.01,9.01", "3.01", "1.03", "", ""])
    kinds = [e[2] for e in ev]
    assert kinds == ["delisting_notice", "bankruptcy", "late_10k"]


def test_annual_records_point_in_time_and_prior_year():
    f = _facts_df(_company(7, years=range(2015, 2018)))
    # a restated 2016 net income filed in 2018 must not replace the first-filed value
    f = pd.concat([f, _facts_df([(7, "net_income", pd.Timestamp("2016-12-31"), pd.Timestamp("2016-01-01"),
                                  pd.Timestamp("2018-02-25"), "10-K", -999.0)])])
    r = V.annual_records(f)
    r16 = r[r["end"] == "2016-12-31"].iloc[0]
    assert r16["available"] == pd.Timestamp("2017-02-25")
    assert r16["net_income"] > 0
    assert np.isclose(r16["revenue_p"], 1000)
    assert r16["shares"] == 100


def test_flags_separate_good_and_bad_companies():
    f = _facts_df(_company(1, True) + _company(2, False))
    r = V.accounting_flags(V.annual_records(f))
    fl = V.flag_table(r)
    last = r["end"] == "2020-12-31"
    good, bad = fl[last & (r["cik"] == 1)].iloc[0], fl[last & (r["cik"] == 2)].iloc[0]
    assert good[["coverage", "accruals", "dilution"]].sum() == 0
    assert bad["coverage"] == 1 and bad["accruals"] == 1 and bad["dilution"] == 1
    assert r.loc[last & (r["cik"] == 1), "f_score"].iloc[0] > r.loc[last & (r["cik"] == 2), "f_score"].iloc[0]


def test_split_factor_and_split_like():
    rows = pd.DataFrame({"ticker": ["A", "A", "B"],
                         "d": pd.to_datetime(["2015-01-01", "2021-01-01", "2015-01-01"])})
    splits = pd.DataFrame({"ticker": ["A", "A"], "date": pd.to_datetime(["2016-06-01", "2020-06-01"]),
                           "split": [2.0, 0.1]})
    f = V.split_factor(rows, splits, "d")
    assert np.allclose(f.to_numpy(), [0.2, 1.0, 1.0])
    s = V.split_like(pd.Series([1.0, 0.5, 0.12, 0.3]))        # 2:1 and 3:2 look like splits, +12%/+30% do not
    assert s.tolist() == [True, True, False, False]


def test_event_flags_and_outcomes_are_causal():
    keys = pd.DataFrame({"cik": [1, 1, 2], "d": pd.to_datetime(["2020-01-31", "2021-06-30", "2020-01-31"])})
    ev = pd.DataFrame({"cik": [1, 2], "date": pd.to_datetime(["2020-03-01", "2019-12-01"]),
                       "event": ["late_10k", "bankruptcy"]})
    fl = V.event_flags(keys, ev, "d")
    assert fl.tolist() == [0.0, 0.0, 0.0]                     # 1: notice comes after; 2: bankruptcy isn't a flag
    keys2 = pd.DataFrame({"cik": [1, 1], "d": pd.to_datetime(["2020-04-30", "2021-06-30"])})
    assert V.event_flags(keys2, ev, "d").tolist() == [1.0, 0.0]
    out = V.outcome_within(keys, ev, ["late_10k"], "d")
    assert out.tolist() == [True, False, False]


def _prices(tickers, good):
    days = pd.bdate_range("2010-01-01", "2026-06-30")
    rows = []
    rng = np.random.default_rng(0)
    for t, gd in zip(tickers, good):
        drift = 0.0006 if gd else -0.0002
        px = 20 * np.exp(np.cumsum(drift + 0.01 * rng.standard_normal(len(days))))
        rows.append(pd.DataFrame({"date": days, "ticker": t, "close": px, "adj": px, "volume": 1e6,
                                  "split": 0.0}))
    return pd.concat(rows, ignore_index=True)


def test_pipeline_end_to_end():
    n = 40
    ciks = list(range(100, 100 + n))
    good = [i % 2 == 0 for i in range(n)]
    rows = []
    for c, g in zip(ciks, good):
        rows += _company(c, g, shares=100e6 * (1 + (c % 5)))
    f = _facts_df(rows)
    rec = V.accounting_flags(V.annual_records(f))
    tick = pd.DataFrame({"cik": ciks, "yahoo": [f"T{c}" for c in ciks]})
    comp = pd.DataFrame({"sic": [3000.0] * n}, index=pd.Index(ciks, name="cik"))
    events = pd.DataFrame({"cik": [101], "date": pd.to_datetime(["2015-03-01"]), "event": ["late_10k"]})
    m, sp = V.monthly(_prices(tick["yahoo"], good))
    assert m["fwd"].notna().mean() > 0.9
    x = V.build_panel(m, sp, rec.assign(public_float=np.nan), tick, comp, events)   # mcap check by shares
    assert x["month"].min() >= pd.Period(V.START, "M")
    assert x.groupby("month").size().median() >= n - 2          # falling stocks can drop below $5
    # point in time: a month's record was filed on or before the month end
    assert (x["available"] <= x["date"]).all()
    assert x.loc[x["cik"] == 101, "filing"].max() == 1.0
    books = V.strategies(x)
    for b in books.values():
        assert np.isfinite(b["net"]).all()
        assert (b["net"] <= b["gross"] + 1e-12).all()
    rf = pd.Series(0.0, index=books["cheap 30%"].index)
    res = V.evaluate(books, rf, pd.Series(0.01, index=rf.index))
    clean = res[(res.period == "full 2012-") & res.strategy.str.startswith("cheap, clean")]
    trap = res[(res.period == "full 2012-") & res.strategy.str.startswith("cheap, trap")]
    assert len(clean) and len(trap)
    ev = pd.DataFrame({"cik": [101, 103], "date": pd.to_datetime(["2016-01-01", "2026-12-01"]),
                       "event": ["bankruptcy", "delisting_notice"]})
    blow, byflag = V.blowup_study(rec, comp, ev)
    assert set(blow["group"]) >= {"all", "cheap 30%"}
    assert blow["reports"].max() > 0
    txt = V.report(res, V.flag_returns(x, rf), blow, byflag, V.latest_picks(x, pd.Series(dtype=str)),
                   {"data": "synthetic", "last_month": "2026-05"})
    assert "## B." in txt


def test_mcap_check_drops_wrong_share_units():
    m = pd.DataFrame({"ticker": ["A", "B", "C"], "month": pd.PeriodIndex(["2020-06"] * 3, freq="M"),
                      "close": [10.0, 10.0, 10.0]})
    x = pd.DataFrame({"ticker": ["A", "B", "C"], "close": [20.0, 20.0, 20.0],
                      "shares": [1e8, 1e11, 1e8], "shares_wavg": [1e8, 1e8, 1e8],
                      "public_float": [8e8, 8e8, np.nan],
                      "float_date": pd.to_datetime(["2020-06-30", "2020-06-30", "NaT"])})
    x["mcap"] = x["close"] * x["shares"]
    out = V.mcap_check(x, m)
    assert out["ticker"].tolist() == ["A", "C"]          # B: shares tagged in thousands of the real count
    x["dv"] = [1e7, 1e7, 1e3]                            # C: $2B "company" trading $1k a day
    assert V.mcap_check(x, m)["ticker"].tolist() == ["A"]
