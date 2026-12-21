"""Signal lab, macro board/relationships and market breadth/flows readers (synthetic data, no network)."""
import json
import time

import numpy as np
import pandas as pd
import pytest

from qts.gui import macro as MA
from qts.gui import marketwatch as MW
from qts.gui import signal_lab as SL


def _panel(n_days=600, n_stocks=60, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2022-01-03", periods=n_days)
    cols = [f"S{i:02d}" for i in range(n_stocks)]
    alpha = pd.DataFrame(rng.normal(size=(n_days, n_stocks)), index=idx, columns=cols)   # known one day early
    ret = 0.004 * alpha.shift(1).fillna(0) + rng.normal(scale=0.01, size=(n_days, n_stocks))
    close = 100 * (1 + ret).cumprod()
    vol = pd.DataFrame(rng.integers(1e5, 1e6, size=(n_days, n_stocks)).astype(float), index=idx, columns=cols)
    return close, vol, alpha


# --------------------------------------------------------------------------------------------- signal lab
def test_signal_lab_finds_a_planted_signal_and_ignores_noise():
    close, vol, alpha = _panel()
    noise = pd.DataFrame(np.random.default_rng(1).normal(size=alpha.shape), index=alpha.index, columns=alpha.columns)
    fwd = SL.fwd_returns(close, 1)
    good = SL.ic_stats(SL.ic_series(alpha, fwd), 1)
    bad = SL.ic_stats(SL.ic_series(noise, fwd), 1)
    assert good["mean"] > 0.2 and good["t"] > 5
    assert abs(bad["mean"]) < 0.03 and abs(bad["t"]) < 3
    # composite: the planted signal dominates; negative weight flips it
    comp = SL.composite({"a": alpha, "n": noise}, {"a": 1.0, "n": 0.2})
    assert SL.ic_stats(SL.ic_series(comp, fwd), 1)["mean"] > 0.15
    flip = SL.composite({"a": alpha}, {"a": -1.0})
    assert SL.ic_stats(SL.ic_series(flip, fwd), 1)["mean"] < -0.15
    with pytest.raises(ValueError):
        SL.composite({"a": alpha}, {"a": 0.0})
    # quantiles rise with the signal, long-short grows
    summ, curve = SL.quantiles(alpha, fwd, 1, 5)
    assert list(summ["quantile"]) == [1, 2, 3, 4, 5]
    assert summ["mean_return"].iloc[-1] > summ["mean_return"].iloc[0] and curve.iloc[-1] > 1.5
    # decay: strongest at one day
    dec = SL.decay(alpha, close, horizons=(1, 5, 20), every=1)
    assert dec["mean_ic"].iloc[0] > dec["mean_ic"].iloc[-1]
    # fitted weights favour the real signal, out of sample too
    f = SL.fit_weights({"a": alpha, "n": noise}, close, 1, split=0.5, method="max IR", every=1)
    assert f["weights"]["a"] > 0.8 and f["out_of_sample"]["mean"] > 0.15
    assert abs(sum(abs(v) for v in f["weights"].values) - 1) < 0.01
    # two-way grid and signal correlations
    g = SL.two_way(alpha, noise, fwd, 1)
    assert set(g["qa"]) == set(range(1, 6)) and g.groupby("qa")["r"].mean().is_monotonic_increasing
    c = SL.signal_corr({"a": alpha, "n": noise, "a2": alpha * 2 + 1})
    assert c.loc["a", "a2"] > 0.99 and abs(c.loc["a", "n"]) < 0.05
    top, bot, d = SL.latest(alpha, 5)
    assert d == alpha.index[-1] and top.iloc[0] == alpha.iloc[-1].max()


def test_signal_lab_stats_count_overlap_and_signals_from_prices():
    ic = pd.Series(np.r_[np.full(50, 0.1), np.full(50, 0.0)])
    a, b = SL.ic_stats(ic, 1), SL.ic_stats(ic, 20)
    assert a["mean"] == pytest.approx(0.05) and b["t"] == pytest.approx(a["t"] / np.sqrt(20))
    assert SL.ic_stats(ic, 20, step=20)["t"] == pytest.approx(a["t"])      # sampled every 20 days: no overlap
    close, vol, _ = _panel(400, 20)
    f = SL.cv_features(close, vol, close.mean(axis=1))
    for k in ("ret21", "mom12_1", "hi52_prox", "rsi14", "vol20", "rvol", "obv_slope", "illiq", "beta", "rev5"):
        assert k in f and f[k].shape == close.shape, k
    assert (f["hi52_prox"].dropna() <= 1e-9).all().all()
    for kind in SL.CUSTOM_KINDS:
        x = SL.custom(kind, close, vol, 10, 30)
        assert x.shape == close.shape and x.iloc[-1].notna().all(), kind
    assert SL.custom("return over N days", close, None, 5).iloc[-1].equals(close.iloc[-1] / close.iloc[-6] - 1)
    with pytest.raises(ValueError):
        SL.custom("volume: N-day vs M-day average", close, None, 5)
    z = SL.xs_norm(close, "z")
    assert z.iloc[-1].mean() == pytest.approx(0, abs=1e-9) and z.abs().max().max() <= 3
    r = SL.xs_norm(close, "rank")
    assert r.iloc[-1].between(-0.5, 0.5).all()


# --------------------------------------------------------------------------------------------- macro
def _macro_data():
    d = pd.bdate_range("2014-01-01", "2026-12-18")
    rng = np.random.default_rng(3)
    spx = pd.Series(1000 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(d)))), index=d)
    vix = pd.Series(np.clip(18 + np.cumsum(rng.normal(0, 0.5, len(d))) * 0.1, 9, 80), index=d)
    close = pd.DataFrame({"^SPX": spx, "^VIX": vix, "^VIX3M": vix * 1.1, "HYG": 80.0, "IEF": 100.0, "RSP": 150.0,
                          "SPY": spx / 10, "HG=F": 4.0, "GC=F": 2000.0})
    wk = pd.date_range("2014-01-01", "2026-12-16", freq="W-WED")
    mo = pd.date_range("2014-01-01", "2026-11-01", freq="MS")
    fred = {"WALCL": pd.Series(7_000_000.0, index=wk), "WTREGEN": pd.Series(800_000.0, index=wk),
            "RRPONTSYD": pd.Series(100.0, index=d), "DGS10": pd.Series(4.0 + np.linspace(0, 1, len(d)), index=d),
            "CPIAUCSL": pd.Series(np.linspace(240, 330, len(mo)), index=mo),
            "PAYEMS": pd.Series(np.arange(len(mo)) * 150.0 + 130000, index=mo)}
    return fred, close


def test_macro_series_board_and_formatting():
    fred, close = _macro_data()
    nl = MA.series("net_liq", fred, close)
    assert nl.iloc[-1] == pytest.approx(7000 - 800 - 100)                 # $B: WALCL, TGA in $M; RRP in $B
    assert MA.series("vix_term", fred, close).iloc[-1] == pytest.approx(1 / 1.1)
    cpi = MA.series("CPIAUCSL", fred, close)                                # year-over-year in %
    c = fred["CPIAUCSL"]
    assert cpi.iloc[-1] == pytest.approx((c.iloc[-1] / c.iloc[-13] - 1) * 100)
    assert MA.series("PAYEMS", fred, close).iloc[-1] == pytest.approx(150)
    assert MA.series("BAMLH0A0HYM2", fred, close).empty                    # not loaded: skipped, no error
    B = MA.board(fred, close).set_index("key")
    assert {"^SPX", "net_liq", "CPIAUCSL", "DGS10", "vix_term"} <= set(B.index)
    assert np.isnan(B.loc["CPIAUCSL", "d1"]) and not np.isnan(B.loc["CPIAUCSL", "m1"])   # monthly: no daily change
    spx = close["^SPX"]
    assert B.loc["^SPX", "y1"] == pytest.approx(spx.iloc[-1] / spx.asof(spx.index[-1] - pd.Timedelta(days=365)) - 1)
    assert 0 <= B.loc["^SPX", "pct10y"] <= 1 and len(B.loc["^SPX", "spark"]) > 40
    assert MA.fmt_change(0.25, "abs", "%") == "+25bp" and MA.fmt_change(0.0123, "pct") == "+1.23%"
    assert MA.fmt_value(5899.5, "$B") == "$5,900B" and MA.fmt_value(4.25, "%") == "4.25%"
    live = pd.DataFrame({"^SPX": [9999.0]}, index=[close.index[-1]])
    assert MA.with_live(close, live)["^SPX"].iloc[-1] == 9999.0
    assert set(MA.MARKET_SYMBOLS) >= {"^SPX", "^VIX", "HYG", "IEF", "RSP", "SPY"}
    for k, v in MA.INDICATORS.items():
        assert v[1] in MA.GROUPS and v[2] in ("fred", "yf", "derived") and v[4] in ("abs", "pct"), k


def test_macro_relationships_lead_lag_and_point_in_time():
    idx = pd.date_range("2010-01-01", periods=400, freq="W-FRI")
    x = pd.Series(np.random.default_rng(5).normal(size=400), index=idx)
    y = x.shift(3) + 0.1 * np.random.default_rng(6).normal(size=400)       # x leads y by 3 weeks
    L = MA.lead_lag(x, y, 6).set_index("lag")
    assert L["corr"].idxmax() == 3 and L.loc[3, "corr"] > 0.9
    rc = MA.rolling_corr(x.shift(3), y, 26).dropna()
    assert rc.iloc[-1] > 0.9
    fred, close = _macro_data()
    F = MA.frame(["^SPX", "DGS10", "CPIAUCSL"], fred, close, "weekly", 5)
    assert F.index.freqstr.startswith("W") and F["CPIAUCSL"].notna().iloc[-1]
    T = MA.transform(F, "change")
    assert T["^SPX"].iloc[-1] == pytest.approx(np.log(F["^SPX"].iloc[-1] / F["^SPX"].iloc[-2]))
    assert T["DGS10"].iloc[-1] == pytest.approx(F["DGS10"].iloc[-1] - F["DGS10"].iloc[-2])
    assert MA.corr(T).shape == (3, 3)
    # FRED values are used only from their publication date
    dates = close.index
    p = MA.pit_daily("PAYEMS", fred, close, dates)
    lag = MA.fred_lag("PAYEMS")
    first_seen = p.dropna().index[0]
    assert first_seen == dates[dates >= pd.Timestamp("2014-02-01") + pd.Timedelta(days=lag)][0]  # first change + lag
    cpi = MA.series("CPIAUCSL", fred, close)                                 # latest month: not known before its lag
    pc = MA.pit_daily("CPIAUCSL", fred, close, dates)
    pub = cpi.index[-1] + pd.Timedelta(days=MA.fred_lag("CPIAUCSL"))
    assert pc.asof(pub - pd.Timedelta(days=1)) == pytest.approx(cpi.iloc[-2])
    assert pc.asof(pub + pd.Timedelta(days=3)) == pytest.approx(cpi.iloc[-1])
    # a predictor planted into the index's future returns is found; the result is sorted by |corr|
    fwd = np.log(close["^SPX"].shift(-21) / close["^SPX"])
    close2 = close.copy()
    close2["^VIX"] = 20 + 50 * fwd.rolling(5, min_periods=1).mean().fillna(0)
    P = MA.predictive(["^VIX", "vix_term"], fred, close2, "^SPX", 21, "3-month change", 10)
    assert len(P) and P.iloc[0]["key"] == "^VIX" and P.iloc[0]["corr"] > 0.3
    Cd = MA.conditional("^VIX", fred, close2, "^SPX", 21, 5, "z-score", 10)
    assert list(Cd["bin"]) == [1, 2, 3, 4, 5] and Cd["now"].sum() <= 1


# --------------------------------------------------------------------------------------------- breadth & flows
def test_breadth_snapshot_sectors_and_concentration():
    close, vol, _ = _panel(300, 40)
    br = MW.breadth(close, vol)
    last = close.iloc[-1] / close.iloc[-2] - 1
    assert br["advancers"].iloc[-1] == (last > 0).sum() and br["pct_up"].iloc[-1] == pytest.approx((last > 0).mean())
    assert br["ad_line"].iloc[-1] == (br["advancers"] - br["decliners"]).sum()
    assert 0 <= br["above_200d"].iloc[-1] <= 1 and br["new_highs"].iloc[-1] >= 0
    assert br["up_volume_share"].between(0, 1).all() or br["up_volume_share"].isna().any()
    cons = pd.DataFrame({"ticker": close.columns, "name": "x", "weight": np.r_[[0.3], np.full(39, 0.7 / 39)],
                         "sector": ["Tech"] * 20 + ["Energy"] * 20})
    d = dict(close=close, volume=vol, high=close * 1.01, low=close * 0.99)
    snap = MW.snapshot(d, cons)
    assert len(snap) == 40 and snap["contribution"].sum() == pytest.approx((cons["weight"].values * last.values).sum())
    sec = MW.sectors(snap)
    assert set(sec["sector"]) == {"Tech", "Energy"} and sec["stocks"].sum() == 40
    cc = MW.concentration(snap, top=1)
    assert cc["top"] == ["S00"] and cc["top_weight"] == pytest.approx(0.3)


def test_flows_rotation_leverage_and_positioning():
    rng = np.random.default_rng(9)
    idx = pd.bdate_range("2024-01-01", periods=300)
    tick = ["SPY", "XLK", "XLE", "TQQQ", "SQQQ", "TLT"]
    close = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (300, len(tick))), axis=0)), index=idx,
                         columns=tick)
    close["XLK"] = close["SPY"] * np.linspace(1, 1.3, 300)                  # steadily beats SPY
    vol = pd.DataFrame(1e6, index=idx, columns=tick)
    vol["TQQQ"], vol["SQQQ"] = 3e6, 1e6
    d = dict(close=close, volume=vol, high=close * 1.01, low=close * 0.99)
    F = MW.flows(d).set_index("ticker")
    assert {"SPY", "XLK", "TQQQ"} <= set(F.index) and F.loc["XLK", "rs_1m"] > 0
    assert F.loc["SPY", "cmf20"] == pytest.approx(0, abs=1e-9)             # closes mid-range: no pressure
    R = MW.rotation(close, ["XLK", "XLE"])
    last = R[R["last"]].set_index("ticker")
    assert last.loc["XLK", "ratio"] > 100 and R.groupby("ticker").size().max() <= 6
    LS = MW.leverage_sentiment(d)
    assert LS["TQQQ/SQQQ"].iloc[-1] == pytest.approx(3 * close["TQQQ"].iloc[-1] /
                                                     (3 * close["TQQQ"].iloc[-1] + close["SQQQ"].iloc[-1]))
    dts = pd.date_range("2020-01-07", periods=200, freq="W-TUE")
    cf = pd.DataFrame({"date": dts, "code": "13874+", "oi": 1000.0,
                       "asset_mgr_positions_long": np.linspace(500, 700, 200), "asset_mgr_positions_short": 100.0,
                       "lev_money_positions_long": 100.0, "lev_money_positions_short": 300.0,
                       "dealer_positions_long": 50.0, "dealer_positions_short": 60.0})
    P = MW.positioning(cf).set_index("group")
    assert P.loc["Asset managers", "net_pct_oi"] == pytest.approx(0.6)
    assert P.loc["Leveraged funds", "net_pct_oi"] == pytest.approx(-0.2)
    assert P.loc["Asset managers", "pct_since_2010"] == 1.0 and P.loc["Asset managers", "z3y"] > 1
    Hh = MW.positioning_history(cf, "13874+")
    assert list(Hh.columns) == ["Asset managers", "Leveraged funds", "Dealers"] and len(Hh) == 200


def test_refresh_schedule_and_live_merge(tmp_path, monkeypatch):
    monkeypatch.setattr(MW, "CACHE", tmp_path)
    monkeypatch.setattr(MW, "STATUS", tmp_path / "status.json")
    monkeypatch.setattr(MW, "LOCK", tmp_path / "_worker.json")
    now = time.time()
    assert set(MW.due(["daily", "cftc"], now)) == {"daily", "cftc"}          # nothing cached yet
    (tmp_path / "status.json").write_text(json.dumps({
        "daily": {"ok_ts": now - 60, "attempt_ts": now - 60},
        "cftc": {"ok_ts": now - 3 * 86400, "attempt_ts": now - 60, "error": "down"},
        "fred": {"ok_ts": 0, "attempt_ts": now - 7200, "error": "down"}}))
    assert MW.due(["daily", "cftc", "fred"], now) == ["fred"]                # fresh / failed a minute ago / retry
    st = json.loads((tmp_path / "status.json").read_text())
    st["fred"] = {"ok_ts": 0, "attempt_ts": now - 2000, "running": True}     # worker killed mid-download
    (tmp_path / "status.json").write_text(json.dumps(st))
    assert MW.due(["fred"], now) == ["fred"]
    assert not MW.worker_alive()
    # the live snapshot replaces today's bar; crypto weekend rows do not leak into the stock frames
    idx = pd.bdate_range("2026-12-01", "2026-12-18")
    base = pd.DataFrame({"AAA": np.arange(len(idx), dtype=float) + 1, "BBB": 5.0}, index=idx)
    pd.to_pickle({k: base for k in ("close", "high", "low", "volume")}, tmp_path / "daily.pkl")
    lv_idx = pd.DatetimeIndex(["2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21"])
    lv = pd.DataFrame({"AAA": [50.0, np.nan, np.nan, 60.0], "BBB": [6.0, np.nan, np.nan, 7.0]}, index=lv_idx)
    pd.to_pickle({k: lv for k in ("close", "high", "low", "volume")} | {"fetched": now}, tmp_path / "live.pkl")
    d = MW.daily()
    assert d["close"].index[-1] == pd.Timestamp("2026-12-21") and d["close"].loc["2026-12-18", "AAA"] == 50.0
    assert pd.Timestamp("2026-12-19") not in d["close"].index
    open_, frac = MW.us_session(pd.Timestamp("2026-12-21 12:45", tz="America/New_York"))
    assert open_ and frac == pytest.approx(0.5)
    assert MW.us_session(pd.Timestamp("2026-12-19 12:00", tz="America/New_York")) == (False, 1.0)
