import json
from datetime import datetime, timezone

import pytest

from qts.intel import classify as C
from qts.intel import report as R


def test_sector_and_size():
    assert C.sector(3674) == "Industrials" or C.sector(3674) == "Technology"
    assert C.sector(7372) == "Technology" and C.sector(2834) == "Health Care" and C.sector(6022) == "Financials"
    assert C.sector(6798) == "Real Estate" and C.sector(1311) == "Energy" and C.sector(None) == "Other"
    assert C.size_class(3e12) == "mega-cap" and C.size_class(50e6) == "micro-cap"


def test_profile_flags_failing_company():
    f = dict(revenue=[2e6, 1e6, "2025-12-31"], net_income=[-30e6, -20e6, "2025-12-31"], cash=[5e6, 20e6, "x"],
             op_cash_flow=[-25e6, -15e6, "x"], equity=[-3e6, 10e6, "x"], shares=[100e6, 40e6, "x"])
    forms = [("NT 10-Q", "2099-01-01"), ("S-1", "2099-01-01"), ("424B4", "2099-01-02"), ("S-3", "2099-01-03")]
    p = C.profile(f, 0.5, forms)
    assert p["status"] == "likely failing / high risk" and p["risk_score"] >= 45
    assert any("dilution" in x for x in p["flags"]) and any("late" in x for x in p["flags"])
    good = C.profile(dict(revenue=[130e9, 100e9, "x"], net_income=[30e9, 20e9, "x"], cash=[50e9, 40e9, "x"],
                          op_cash_flow=[40e9, 30e9, "x"], equity=[100e9, 90e9, "x"], shares=[1e9, 1e9, "x"]), 300.0)
    assert good["status"] == "healthy" and "growth" in good["tags"] and "mega-cap" in good["tags"]


def test_explain_items():
    e = C.explain("8-K", ["4.02", "9.01"])
    assert "RELIED ON" in e["meaning"] and e["tone"] == -2 and e["materiality"] == 3
    assert C.explain("NT 10-K", [])["tone"] == -2


def test_report_build_offline(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "ROOT", tmp_path)
    monkeypatch.setattr(R.edgar, "tickers", lambda: {1: ("GOOD", "Good Corp"), 2: ("BAD", "Bad Inc")})
    monkeypatch.setattr(R.edgar, "company", lambda cik: dict(sic=7372 if cik == 1 else 2834,
                                                           forms=[] if cik == 1 else [("NT 10-Q", "2099-01-01")]))
    monkeypatch.setattr(R.edgar, "facts", lambda cik: dict(
        shares=[1e9, 1e9, "x"], revenue=[50e9, 40e9, "x"], net_income=[5e9, 4e9, "x"],
        op_cash_flow=[6e9, 5e9, "x"]) if cik == 1 else dict(shares=[80e6, 20e6, "x"], equity=[-1e6, 1e6, "x"]))
    monkeypatch.setattr(R, "market_snapshot", lambda: {"QQQ": dict(last=600.0, day=0.01, vs_200d=0.05)})
    monkeypatch.setattr(R, "watchlist", lambda: ({"GOOD"}, "s"))
    now = datetime(2026, 11, 14, 15, tzinfo=timezone.utc)
    filings = [dict(form="8-K", company="Good Corp", cik=1, updated="2026-11-14T14:30:00+00:00", items=["2.02"],
                    url="u1", accession="a1"),
               dict(form="8-K", company="Bad Inc", cik=2, updated="2026-11-14T14:40:00+00:00", items=["3.01"],
                    url="u2", accession="a2"),
               dict(form="8-K", company="Unlisted", cik=3, updated="2026-11-14T14:40:00+00:00", items=[], url="u3",
                    accession="a3")]
    o = R.build(hours=1, ai=False, filings=filings, prices={"GOOD": 200.0, "BAD": 0.4}, now=now)
    rows = {r["ticker"]: r for r in o["filings"]}
    assert set(rows) == {"GOOD", "BAD"}                                   # unlisted skipped
    assert rows["GOOD"]["mine"] and rows["GOOD"]["sector"] == "Technology"
    assert rows["BAD"]["status"] == "likely failing / high risk" and "DELISTING" in rows["BAD"]["meaning"]
    md = next((tmp_path / "intel").glob("*/*.md")).read_text()
    assert "Your holdings and candidates" in md and "Red flags" in md and "### Health Care" in md
    again = R.build(hours=1, ai=False, filings=filings, prices={}, now=now)
    assert again["filings"] == []                                         # each filing reported once
