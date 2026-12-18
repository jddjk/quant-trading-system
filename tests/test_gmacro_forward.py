"""Forward recorder of the put-writing signal: append-only ledger, backfill flags, lagged gates, books."""
import numpy as np
import pandas as pd
import pytest

from qts.gmacro import forward as F


def _market(n=1200, seed=0, vix_level=30.0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2020-01-01", periods=n)
    spx = pd.Series(3000 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, n))), index=idx)
    vix = pd.Series(vix_level + rng.normal(0, 1, n), index=idx)
    return pd.DataFrame({"spx": spx, "vix": vix, "irx": 4.0, "put_index": spx * 0.5})


def test_first_run_records_latest_day_only(tmp_path):
    led, added = F.record(tmp_path, _market(), None)
    assert len(led) == 1 and added == [_market().index[-1].date()]
    assert led.backfilled.iloc[0] == 0
    assert (tmp_path / "REPORT.md").exists() and (tmp_path / "books.csv").exists()


def test_rows_are_never_rewritten_and_gaps_are_backfilled(tmp_path):
    m = _market()
    F.record(tmp_path, m.iloc[:-5], None)
    first = pd.read_csv(tmp_path / "signals.csv")
    revised = m.copy()
    revised.loc[:, "vix"] += 5.0                           # a later data revision must not change the record
    led, added = F.record(tmp_path, revised, None, max_backfill=10)
    assert len(added) == 5
    after = pd.read_csv(tmp_path / "signals.csv")
    pd.testing.assert_frame_equal(after.iloc[:1], first)
    assert after.backfilled.tolist() == [0, 1, 1, 1, 1, 0]
    _, again = F.record(tmp_path, revised, None)            # same day twice: nothing added
    assert again == [] and len(pd.read_csv(tmp_path / "signals.csv")) == 6


def test_backfill_is_capped(tmp_path):
    m = _market()
    F.record(tmp_path, m.iloc[:-30], None)
    _, added = F.record(tmp_path, m, None, max_backfill=3)
    assert len(added) == 4                                  # 3 backfilled + the live day


def test_gates_use_the_previous_day():
    s = F.compute_signals(_market())
    ok = s.dropna(subset=["vrp_prev"])
    assert np.allclose(ok.vrp_prev.iloc[1:].to_numpy(), s.vrp_forecast.shift(1).loc[ok.index[1:]].to_numpy())
    assert ((ok.gate_vrp2 == 1) == (ok.vrp_prev > F.VRP_MIN)).all()
    macro = pd.Series(np.where(np.arange(len(s)) % 2, 1.0, -1.0), index=s.index)
    s2 = F.compute_signals(_market(), macro)
    assert ((s2.gate_macro.iloc[1:] == 1) == (macro.shift(1).iloc[1:] >= 0)).all()


def test_closed_gate_book_earns_tbills(tmp_path):
    m = _market(vix_level=5.0)                              # VIX far below realised vol: VRP gate stays shut
    F.record(tmp_path, m.iloc[:-40], None)
    led, _ = F.record(tmp_path, m, None, max_backfill=60)
    assert (led.gate_vrp2 == 0).all()
    books, pos = F.run_books(led)
    nav = books["VRP>2"]
    assert nav.iloc[-1] == pytest.approx((1 + 0.04 / 252) ** (len(nav) - 1), rel=1e-9)
    assert pos["VRP>2"]["writes"] == 0 and pos["always"]["writes"] == pos["always"]["rolls"] == 2
    assert "macro prior not bearish" not in books           # no macro record: no macro book


def test_next_roll_schedule():
    assert F.next_roll(1) == 0 and F.next_roll(2) == 20 and F.next_roll(21) == 1 and F.next_roll(22) == 0
