"""Leveraged products outside the screener's catalog (RAMZ = -2x DRAM, a fund with ~180 days of history), the
what-if cache file being read while it is rewritten, and the no-model price range for short histories."""
import json

import numpy as np
import pandas as pd
import pytest

from qts.letf_screen import any_product as AP
from qts.letf_screen import model as M
from qts.gui import ticker_info as TI
from tests.test_letf_screen import _px


def _fetcher(frames: dict[str, pd.Series]):
    def fetch(tickers):
        return pd.DataFrame({t: frames[t] for t in tickers if t in frames})
    return fetch


def _young_fund(seed=1, n_long=1500, n_young=180, beta=2.0):
    """A long proxy index and a young fund that follows it (beta x its returns) for its last n_young days."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2020-01-01", periods=n_long)
    r = rng.normal(0.0004, 0.012, n_long)
    proxy = pd.Series(100 * np.exp(np.cumsum(r)), index=idx)
    ry = beta * r[-n_young:] + rng.normal(0, 0.004, n_young)
    young = pd.Series(40 * np.exp(np.cumsum(ry)), index=idx[-n_young:])
    return proxy, young


def test_underlying_history_rebuilt_from_best_proxy():
    proxy, young = _young_fund()
    noise = pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(9).normal(0, 0.01, len(proxy)))), index=proxy.index)
    s, info = AP.underlying_history("YNG", fetch=_fetcher({"YNG": young}), holdings=lambda u: [],
                                    proxies=pd.DataFrame({"IDX": proxy, "NOISE": noise}))
    assert s is not None and info["proxy"] == "IDX" and info["corr"] > 0.9
    assert len(s) >= AP.MIN_DAYS and s.index[-1] == young.index[-1]
    assert s.iloc[-1] == pytest.approx(young.iloc[-1])
    assert info["scale"] == pytest.approx(2.0, rel=0.15)              # scaled to the fund's own volatility
    tail = s.loc[young.index[0]:].pct_change().dropna()
    assert np.allclose(tail.values, young.pct_change().dropna().values)   # real returns from the fund's first day


def test_underlying_history_refuses_loose_proxies_and_tiny_histories():
    proxy, young = _young_fund()
    unrelated = pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(5).normal(0, 0.01, len(proxy)))),
                          index=proxy.index)
    s, info = AP.underlying_history("YNG", fetch=_fetcher({"YNG": young}), holdings=lambda u: [],
                                    proxies=pd.DataFrame({"X": unrelated}))
    assert s is None and "closely enough" in info["why"]
    s, info = AP.underlying_history("YNG", fetch=_fetcher({"YNG": young.iloc[-10:]}), holdings=lambda u: [])
    assert s is None and "only 10 days" in info["why"]
    long_ = proxy.rename("OLD")
    s, info = AP.underlying_history("OLD", fetch=_fetcher({"OLD": long_}))
    assert s is not None and info["source"] == "own history"


def test_underlying_history_from_holdings_with_korean_suffix():
    proxy, young = _young_fund(seed=4, beta=1.0)
    hold = [dict(ticker="005930.KQ", name="Samsung", weight=0.6)]
    s, info = AP.underlying_history("YNG", fetch=_fetcher({"YNG": young, "005930.KS": proxy}),
                                    holdings=lambda u: hold)
    assert s is not None and info["proxy"] == "its holdings" and info["basket"][0]["ticker"] == "005930.KS"


def test_score_product_matches_screener_method(tmp_path, monkeypatch):
    px = _px()
    data = dict(px=px, rf=px["^IRX"] / 100, regime=pd.Series("reflation", index=px.index))
    data["_states"] = M.states(px, data["regime"])
    # a young fund that follows QQQ at 2x for its last 180 days, and a -2x product on it
    q = px["QQQ"]
    young = pd.Series(30 * np.exp(np.cumsum(2 * np.log(q).diff().iloc[-180:].values)), index=q.index[-180:])
    prod = pd.Series(np.linspace(20, 15, 100), index=q.index[-100:])
    monkeypatch.setattr(M, "ROOT", tmp_path)
    r = AP.score_product("INV2", "YNG", -2, "2X Inverse YNG", data=data,
                         fetch=_fetcher({"YNG": young, "INV2": prod}), holdings=lambda u: [])
    assert r["ok"] and r["history"]["proxy"] == "QQQ" and r["price"] == pytest.approx(15.0)
    assert r["leverage"] == -2 and r["note"].startswith("inverse") and r["asof"] == str(young.index[-1].date())
    assert r["target_bear"] < r["target_bull"] and np.isfinite(r["exp_1m"]) and 0 <= r["p_up_1m"] <= 1
    # where it would rank in the latest screen
    (tmp_path / "letf_screen").mkdir()
    M.screen(data).to_csv(tmp_path / "letf_screen" / "latest.csv", index=False)
    r = AP.score_product("INV2", "YNG", -2, data=data, fetch=_fetcher({"YNG": young, "INV2": prod}),
                         holdings=lambda u: [])
    assert 1 <= r["would_rank"] <= r["of"]


def test_letf_any_and_text(tmp_path, monkeypatch):
    monkeypatch.setattr(TI, "ROOT", tmp_path)
    cls = lambda t: dict(fund=True, leverage=-2.0, underlying="DRAM", name="T-REX 2X Inverse DRAM", wrapper="ETF")  # noqa
    row = dict(ok=True, ticker="RAMZ", underlying="DRAM", leverage=-2.0, name="x", price=15.0, trend="down",
               trend_age_days=35, index_vs_200d=-0.15, exp_1m=-0.16, p_up_1m=0.26, target_bear=10.3,
               target_base=18.6, target_bull=28.8, days_base=9, trend_flip_price=10.3, would_rank=69, of=69,
               note="inverse: decays in bear-market rallies")
    r = TI.letf_any("RAMZ", classify=cls, score=lambda *a: dict(row))
    assert r["in_screen"] is False
    txt = TI.letf_text(r)
    assert "would rank 69 / 69" in txt and "$10.30 / \\$18.60 / \\$28.80" in txt and "inverse" in txt
    import numpy as np_
    txt2 = TI.letf_text(dict(row, in_screen=True, rank=1, shortlist=np_.bool_(True), note=float("nan")))
    assert "rank 1 / 69" in txt2 and "on the shortlist" in txt2 and "nan" not in txt2
    assert TI.letf_any("AAPL", classify=lambda t: dict(fund=False, leverage=None, underlying=None)) is None
    bad = TI.letf_any("RAMZ", classify=cls, score=lambda *a: (_ for _ in ()).throw(RuntimeError("offline")))
    assert bad["ok"] is False and "offline" in TI.letf_text(bad)


def test_extra_rank_cache_survives_partial_files(tmp_path, monkeypatch):
    from qts.paper import extra_rank as XR
    monkeypatch.setattr(XR, "OUT", tmp_path)
    (tmp_path / "RAMZ.json").write_text("")                     # caught mid-write by an older worker
    assert XR.cached("RAMZ") is None
    (tmp_path / "RAMZ.json").write_text('{"as_of": "2026-12')   # truncated
    assert XR.cached("ramz") is None
    XR._write({"RAMZ": {"as_of": "2026-12-21", "strategies": {}}}, [])
    assert XR.cached("RAMZ")["as_of"] == "2026-12-21"
    assert not list(tmp_path.glob("*.tmp"))
    assert json.loads((tmp_path / "RAMZ.json").read_text())["pending"] == []


def test_vol_range_for_short_history():
    from qts.paper.extra_rank import vol_range
    rng = np.random.default_rng(2)
    c = pd.Series(15 * np.exp(np.cumsum(rng.normal(0, 0.03, 103))), index=pd.bdate_range("2026-07-28", periods=103))
    v = vol_range(c, float(c.iloc[-1]), 0.02)
    assert v["days"] == 103 and v["sigma_20d"] == pytest.approx(0.03 * np.sqrt(20), rel=0.25)
    assert v["bad_case_20d"] < v["price"] < v["target_20d"] < v["good_case_20d"]
    assert vol_range(c.iloc[:10], 15.0, 0.02) is None


def test_letf_tables_and_range_table():
    row = dict(ok=True, in_screen=False, ticker="RAMZ", underlying="DRAM", leverage=-2.0, price=15.0, trend="down",
               favourable=True, trend_age_days=35, index_vs_200d=-0.15, index_vol=0.94, exp_1m=-0.16, p_up_1m=0.26,
               bear_1m=-0.46, bull_1m=0.02, target_bear=10.3, target_base=18.6, target_bull=28.8, days_bear=5,
               days_base=9, days_bull=36, trend_flip_price=10.3, trend_alive_1m=0.69, trend_alive_3m=0.37,
               would_rank=69, of=69, price_date="2026-12-21", note="inverse: decays in bear-market rallies")
    F, S = TI.letf_tables(row)
    assert list(S["scenario"]) == ["Now", "Bear", "Base", "Bull", "Trend flips at"]
    assert S.set_index("scenario").loc["Base", "vs_now"] == pytest.approx(18.6 / 15 - 1)
    assert "breaks" in S.set_index("scenario").loc["Bear", "what"]           # favourable: bear = trend breaks
    assert "DRAM down for 35 days" in F["value"].tolist() and "26%" in F["value"].tolist()
    assert "would rank **69 / 69**" in TI.letf_head(row)
    F2, S2 = TI.letf_tables(dict(ok=False, why="x"))
    assert F2.empty and S2.empty
    R = TI.range_table(dict(price=15.0, target_20d=15.4, good_case_20d=28.3, bad_case_20d=8.0))
    assert list(R["scenario"]) == ["Now", "20-day center", "Good case", "Bad case"]
    assert R["vs_now"].iloc[-1] == pytest.approx(8 / 15 - 1)
