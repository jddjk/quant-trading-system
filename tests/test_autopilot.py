import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from qts import autopilot
from qts.paper.live import estimate

NY = ZoneInfo("America/New_York")


def test_next_run_skips_weekends_and_handles_dst():
    fri_eve = datetime(2026, 11, 6, 17, 0, tzinfo=NY)              # Friday after the run time
    assert autopilot.next_run(fri_eve) == datetime(2026, 11, 9, 16, 45, tzinfo=NY)   # Monday
    mon_morning = datetime(2026, 11, 9, 9, 0, tzinfo=NY)
    assert autopilot.next_run(mon_morning).date() == date(2026, 11, 9)
    # given in Korea time: Tuesday 07:00 KST == Monday 17:00 New York -> next run Tuesday 16:45 NY
    kst = datetime(2026, 11, 10, 7, 0, tzinfo=ZoneInfo("Asia/Seoul"))
    assert autopilot.next_run(kst) == datetime(2026, 11, 10, 16, 45, tzinfo=NY)
    # DST switch (US: 2027-03-14): wall-clock time in New York stays 16:45
    assert autopilot.next_run(datetime(2027, 3, 12, 18, 0, tzinfo=NY)).hour == 16


def test_autopilot_loop_runs_each_weekday_until_end(monkeypatch, tmp_path):
    monkeypatch.setattr("qts.config.ROOT", tmp_path)
    calls = []
    monkeypatch.setattr(autopilot, "daily_step", lambda s, log, **k: calls.append(1) or True)
    monkeypatch.setattr(autopilot, "keep_awake", lambda log: None)
    monkeypatch.setattr(autopilot, "preview_step", lambda s, log: None)
    monkeypatch.setattr(autopilot, "refresh_step", lambda s, log, now=None: None)
    now = [datetime(2026, 11, 8, 12, 0, tzinfo=NY)]                 # Sunday noon
    autopilot.run(date(2026, 11, 13), [], clock=lambda: now[0],
                  sleeper=lambda s: now.__setitem__(0, now[0] + timedelta(seconds=s)))
    assert len(calls) == 1 + 5                                       # initial + Mon..Fri
    assert (tmp_path / "paper" / "FINAL_REPORT_2026-11-13.md").exists()


def test_live_estimate_applies_pending_fills_at_open(tmp_path):
    d = tmp_path / "acct"
    d.mkdir()
    (d / "state.json").write_text(json.dumps({"engine": {
        "portfolio": {"cash": 100000.0, "shares": {}, "dry_powder": 0.0},
        "pending": {"targets": {"AAA": 0.5, "SHY": 0.5}, "decided": "2026-11-06"}}}))
    pd.DataFrame({"date": ["2026-11-06"], "nav": [100000.0]}).to_csv(d / "ledger.csv", index=False)
    last = pd.Series({"AAA": 110.0, "SHY": 80.0})
    opn = pd.Series({"AAA": 100.0, "SHY": 80.0})
    r = estimate(d, last, opn, pd.Timestamp("2026-11-09 11:00"))
    assert abs(r["nav"] - 105000.0) < 1e-6 and r["positions"] == 2   # +10% on half the book
    r0 = estimate(d, last, opn, pd.Timestamp("2026-11-06 15:00"))     # before the fill day: still cash
    assert abs(r0["nav"] - 100000.0) < 1e-6


def test_autopilot_interleaves_broker_step(monkeypatch, tmp_path):
    monkeypatch.setattr("qts.config.ROOT", tmp_path)
    seq = []
    monkeypatch.setattr(autopilot, "daily_step", lambda s, log, **k: seq.append("paper") or True)
    monkeypatch.setattr(autopilot, "broker_step", lambda b, s, log: seq.append("broker") or True)
    monkeypatch.setattr(autopilot, "keep_awake", lambda log: None)
    monkeypatch.setattr(autopilot, "preview_step", lambda s, log: seq.append("preview"))
    monkeypatch.setattr(autopilot, "refresh_step", lambda s, log, now=None: None)
    now = [datetime(2026, 11, 8, 12, 0, tzinfo=NY)]
    autopilot.run(date(2026, 11, 10), [], clock=lambda: now[0],
                  sleeper=lambda s: now.__setitem__(0, now[0] + timedelta(seconds=s)),
                  broker=("toss", "v5_deep_100", (10, 30)))
    assert seq == ["paper", "preview", "broker", "paper", "preview", "broker", "paper", "preview"]
