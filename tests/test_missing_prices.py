"""One ticker missing from a Yahoo download must never change or destroy a paper account (2026-12-30: HON)."""
import json
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from qts.data import store, yahoo
from qts.data.base import Panel
from qts.data.store import MarketData
from qts.paper import runner as R

NAME = "base_momentum_12_1"


def _without(md: MarketData, tickers) -> MarketData:
    """`md` as a download that returned no prices at all for `tickers`."""
    p = Panel(**{f: getattr(md.stocks, f).copy() for f in Panel.FIELDS})
    for f in Panel.FIELDS:
        getattr(p, f)[list(tickers)] = 0.0 if f in ("dividends", "splits") else np.nan
    return replace(md, stocks=p)


def _run(monkeypatch, tmp_path, md, init=None):
    monkeypatch.setattr(R, "load_market_data", lambda max_age_h=0: md)
    R.run([NAME], paper_dir=tmp_path / "paper", models_dir=tmp_path / "models", _test_init_date=init)


def _files(tmp_path):
    return {f.name: f.read_bytes() for f in (tmp_path / "paper" / NAME).iterdir()}


@pytest.fixture
def account(monkeypatch, tmp_path, synth_md):
    """An account that holds stocks, processed up to day 660."""
    idx = synth_md.stocks.close.index
    _run(monkeypatch, tmp_path, synth_md.upto(idx[660]), init=str(idx[640].date()))
    st = json.loads((tmp_path / "paper" / NAME / "state.json").read_text())
    return [t for t in st["engine"]["portfolio"]["shares"] if t in synth_md.stocks.close]


def test_account_is_left_alone_and_catches_up(monkeypatch, tmp_path, synth_md, account):
    idx, before = synth_md.stocks.close.index, _files(tmp_path)
    assert account
    for end in (661, 668):       # a single day, and several days with a rebalance fill in between
        with pytest.raises(SystemExit):
            _run(monkeypatch, tmp_path, _without(synth_md.upto(idx[end]), account[:1]))
        assert _files(tmp_path) == before
    assert account[0] in (tmp_path / "paper" / "LEADERBOARD.md").read_text()
    # complete prices again: the same record as an account that never missed a day
    _run(monkeypatch, tmp_path, synth_md.upto(idx[668]))
    clean = tmp_path / "clean"
    _run(monkeypatch, clean, synth_md.upto(idx[660]), init=str(idx[640].date()))
    _run(monkeypatch, clean, synth_md.upto(idx[668]))
    for f in ("state.json", "ledger.csv", "trades.csv"):
        assert _files(tmp_path)[f] == _files(clean)[f]


def test_queued_ticker_without_price_blocks_the_fill(monkeypatch, tmp_path, synth_md, account):
    idx, p = synth_md.stocks.close.index, tmp_path / "paper" / NAME / "state.json"
    other = next(t for t in synth_md.stocks.close if t not in account)
    st = json.loads(p.read_text())
    st["engine"]["pending"] = dict(targets={other: 0.5}, decided="x", reason="test")
    p.write_text(json.dumps(st))
    before = _files(tmp_path)
    with pytest.raises(SystemExit):
        _run(monkeypatch, tmp_path, _without(synth_md.upto(idx[661]), [other]))
    assert _files(tmp_path) == before


def test_missing_ticker_that_is_not_needed_does_not_block(monkeypatch, tmp_path, synth_md, account):
    idx = synth_md.stocks.close.index
    st = json.loads((tmp_path / "paper" / NAME / "state.json").read_text())
    used = set(account) | set((st["engine"]["pending"] or {}).get("targets", {}))
    other = next(t for t in synth_md.stocks.close if t not in used)
    _run(monkeypatch, tmp_path, _without(synth_md.upto(idx[661]), [other]))
    st = json.loads((tmp_path / "paper" / NAME / "state.json").read_text())
    assert st["meta"]["last_processed"] == str(idx[661].date()) and np.isfinite(st["engine"]["prev_nav"])


def test_broken_books_are_never_saved_again(monkeypatch, tmp_path, synth_md, account):
    idx, p = synth_md.stocks.close.index, tmp_path / "paper" / NAME / "state.json"
    st = json.loads(p.read_text())
    st["engine"]["portfolio"]["cash"] = float("nan")
    p.write_text(json.dumps(st))
    before = _files(tmp_path)
    for end in (660, 661):
        with pytest.raises(SystemExit):
            _run(monkeypatch, tmp_path, synth_md.upto(idx[end]))
    assert _files(tmp_path) == before


def test_no_index_prices_stops_the_run(monkeypatch, tmp_path, synth_md, account):
    before = _files(tmp_path)
    c = synth_md.context
    broken = Panel(**{f: getattr(c, f).assign(SPY=np.nan) for f in Panel.FIELDS})
    with pytest.raises(SystemExit, match="SPY"):
        _run(monkeypatch, tmp_path, replace(synth_md, context=broken))
    assert _files(tmp_path) == before


# ------------------------------------------------------------------ download and cache
FIELDS = ["Adj Close", "Close", "High", "Low", "Open", "Volume", "Dividends", "Stock Splits"]


def _frame(tickers, empty=(), n=5):
    idx = pd.bdate_range("2026-12-01", periods=n)
    return pd.DataFrame({(f, t): np.full(n, np.nan if t in empty else float(10 + i)) for f in FIELDS
                         for i, t in enumerate(sorted(tickers))}, index=idx)


def _provider(monkeypatch, never=()):
    """Yahoo whose batch answer lacks HON; a single request works unless the ticker is in `never`."""
    calls = []

    def download(tickers, **kw):
        calls.append(list(tickers))
        return _frame(tickers, empty=["HON"] if len(tickers) > 1 else never)

    monkeypatch.setattr(yahoo.yf, "download", download)
    return yahoo.YahooProvider(pause_s=0), calls


def test_empty_ticker_is_fetched_again_on_its_own(monkeypatch):
    prov, calls = _provider(monkeypatch)
    p = prov.daily_panel(["AMD", "HON", "ZS"], "2026-12-01")
    assert calls == [["AMD", "HON", "ZS"], ["HON"]]
    assert list(p.close.columns) == ["AMD", "HON", "ZS"] and p.close.notna().all().all()
    assert p.raw_close["HON"].eq(10).all() and p.raw_close["ZS"].eq(12).all()


def test_ticker_yahoo_does_not_have_is_reported(monkeypatch, capsys):
    prov, calls = _provider(monkeypatch, never=["HON"])
    p = prov.daily_panel(["AMD", "HON", "ZS"], "2026-12-01")
    assert len(calls) == 3 and p.close["HON"].isna().all() and p.close["AMD"].notna().all()
    assert "no prices for HON" in capsys.readouterr().out


def test_incomplete_download_does_not_replace_a_complete_cache(monkeypatch, tmp_path):
    monkeypatch.setattr(store, "CACHE_DIR", tmp_path)
    good, _ = _provider(monkeypatch)
    names = ["AMD", "HON", "ZS"]
    store._cached_panel("stocks", names, "2026-12-01", 0, good)
    stamp = (tmp_path / "stocks" / "_stamp").stat().st_mtime_ns
    bad, _ = _provider(monkeypatch, never=["HON"])
    assert store._cached_panel("stocks", names, "2026-12-01", 0, bad).close["HON"].isna().all()
    assert pd.read_pickle(tmp_path / "stocks" / "close.pkl")["HON"].notna().all()
    assert (tmp_path / "stocks" / "_stamp").stat().st_mtime_ns == stamp
