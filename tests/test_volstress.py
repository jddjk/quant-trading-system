"""Volatility & credit stress view (qts.gui.volstress), on synthetic data."""
import numpy as np
import pandas as pd
import pytest

from qts.gui import volstress as VS


def test_vx_expiry_rule():
    # Cboe's calendar: 30 days before the following month's third Friday
    for y, m, d in ((2020, 3, "2020-03-18"), (2024, 8, "2024-08-21"), (2027, 1, "2027-01-20"), (2026, 12, "2026-12-16")):
        assert VS.vx_expiry(y, m) == pd.Timestamp(d)


def _csv(expiry, first, base):
    days = pd.bdate_range(first, expiry)
    lines = ["Trade Date,Futures,Open,High,Low,Close,Settle,Change,Total Volume,EFP,Open Interest"]
    lines += [f"{d:%Y-%m-%d},X,0,0,0,0,{base:.2f},0,10,0,100" for d in days]
    return "\n".join(lines + [f"{expiry:%Y-%m-%d},X,0,0,0,0,0,0,0,0,0"])         # a zero settle is not a price


def test_fetch_vx_holiday_shift_and_reuse(monkeypatch):
    monkeypatch.setattr(VS, "VX_FIRST", (2026, 1))
    today = pd.Timestamp("2026-06-01")
    moved = VS.vx_expiry(2026, 5)
    asked = []

    def get(url):
        d = pd.Timestamp(url[-14:-4])
        asked.append(d)
        e = VS.vx_expiry(d.year, d.month)
        if (d.month == 5 and d != moved - pd.Timedelta(days=1)) or (d.month != 5 and d != e) or d.year > 2026:
            return None
        return _csv(d, "2026-01-02", 15 + d.month)
    vx = VS.fetch_vx(None, today, get)
    assert moved - pd.Timedelta(days=1) in set(vx["expiry"]) and moved not in set(vx["expiry"])
    assert (vx["settle"] > 0).all()
    asked.clear()
    again = VS.fetch_vx(vx, today, get)
    assert VS.vx_expiry(2026, 2) not in asked and VS.vx_expiry(2026, 7) in asked       # expired ones are not re-read
    pd.testing.assert_frame_equal(again, vx)
    with pytest.raises(RuntimeError):
        VS.fetch_vx(None, today, lambda u: None)


def _vx():
    rows = []
    for m in range(1, 7):
        e = VS.vx_expiry(2026, m)
        for d in pd.bdate_range("2025-12-18", min(e, pd.Timestamp("2026-04-30"))):
            back = pd.Timestamp("2026-03-02") <= d <= pd.Timestamp("2026-03-13")
            rows.append(dict(date=d, expiry=e, settle=20 + (-1 if back else 1) * (e - d).days / 30, volume=1, oi=1))
    return pd.DataFrame(rows)


def test_curve_and_series():
    vx = _vx()
    C = VS.curve(vx, "2026-01-21")                       # January's expiry day: it no longer counts
    assert C["expiry"].iloc[0] == VS.vx_expiry(2026, 2) and C["days"].is_monotonic_increasing
    vix = pd.Series(20.0, index=pd.bdate_range("2025-12-18", "2026-04-30"))
    S = VS.vx_series(vx, vix)
    assert (S.loc["2026-03-02":"2026-03-13", "contango"] < 0).all() and (S.loc[:"2026-02-27", "contango"] > 0).all()
    assert S.loc["2026-01-20", ["m1", "m2"]].tolist() == pytest.approx([20 + 1 / 30, 20 + 29 / 30])
    assert S["basis"].iloc[0] == pytest.approx(S["m1"].iloc[0] / 20 - 1)
    assert VS.curve(vx, "2020-01-01").empty


def test_events_one_row_per_episode():
    v = np.full(300, 15.0)
    v[100:110] = [18, 22, 30, 28, 26, 24, 22, 20, 18, 16]
    v[200:203] = [25, 20, 16]
    s = pd.Series(v, index=pd.bdate_range("2020-01-01", periods=300))
    ev = VS.events(s, "spike", 0.4, 5)
    assert len(ev) == 2
    a = ev.iloc[0]
    assert (a.vix_start, a.vix_trigger, a.vix_extreme) == (15, 22, 30) and a.trigger == s.index[101]
    assert a.start < a.trigger < a.extreme and a.move == pytest.approx(1.0)
    cr = VS.events(s, "crash", 0.3, 5)
    assert len(cr) == 2 and cr.iloc[0].vix_start == 30 and (cr["move"] < 0).all()
    ev = VS.add_index(ev, pd.Series(np.linspace(100, 200, 300), index=s.index))
    assert (ev["spx_during"] > 0).all() and (ev["spx_after"] > 0).all()
    assert VS.events(s, "spike", 5.0, 5).empty


def test_target_looks_forward_only_and_leaves_the_end_open():
    v = pd.Series([10, 10, 10, 15, 10, 10, 10.0], index=pd.bdate_range("2020-01-01", periods=7))
    y = VS.target(v, "spike", 0.4, 2)
    assert y.iloc[:5].tolist() == [0, 1, 1, 0, 0] and y.iloc[5:].isna().all()
    c = VS.target(v, "crash", 0.3, 2)
    assert c.iloc[3] == 1 and c.iloc[2] == 0


def _spiky(n=5000, seed=0, every=60):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2005-01-03", periods=n)
    v = 16 * np.exp(0.03 * rng.standard_normal(n))
    warn = rng.standard_normal(n)
    for p in np.sort(rng.choice(np.arange(200, n - 50), n // every, replace=False)):
        v[p:p + 8] = np.maximum(v[p:p + 8], 16 * np.linspace(1.9, 1.1, 8))
        warn[p - 10:p] += 2.5                                                # the planted early warning
    return pd.Series(v, index=idx), pd.Series(warn, index=idx), pd.Series(rng.standard_normal(n), index=idx)


def test_lead_test_finds_the_planted_warning_not_noise_and_skips_revised():
    vix, warn, noise = _spiky()
    P = pd.DataFrame({"^VIX": vix, "vrp": warn, "^SKEW": noise, "NFCI": warn})
    L = VS.lead_test(P, vix, "spike", 0.4, 10, reps=300)
    assert "NFCI" not in set(L["key"])
    top = L.iloc[0]
    assert top["key"] == "vrp" and top["view"] == "level" and top["held_up"] and top["warns_when"] == "high"
    assert top["rate_top"] > 1.5 * top["base"] and top["episodes"] >= VS.MIN_EPISODES
    noise_rows = L[L["key"] == "^SKEW"]
    assert (abs(noise_rows["auc"] - 0.5) < 0.08).all()
    assert VS.lead_test(P, vix, "spike", 9.0, 10, reps=50).empty              # never happened: no verdict


def test_auc_matches_direct_count_and_controls_for_strata():
    rng = np.random.default_rng(3)
    n = 3000
    idx = pd.RangeIndex(n)
    level = rng.integers(0, 2, n)
    y = pd.Series((rng.random(n) < np.where(level == 1, 0.5, 0.05)).astype(float), index=idx)
    y[idx % 100 >= 60] = 0.0                                                  # separate episodes
    x = pd.Series(level * 10 + rng.standard_normal(n), index=idx)             # informative only through the level
    raw = VS.auc_test(x, y, None, bins=3000, reps=5)
    p, q = x[y == 1].values, x[y == 0].values
    assert raw["auc"] == pytest.approx((p[:, None] > q[None]).mean(), abs=1e-6) and raw["auc"] > 0.7
    inside = VS.auc_test(x, y, pd.Series(level, index=idx), reps=200)
    assert inside["lo"] < 0.5 < inside["hi"]


def test_panel_gauges_and_event_study():
    vix, _, _ = _spiky(1500, every=100)
    idx = vix.index
    rng = np.random.default_rng(1)
    close = pd.DataFrame({"^VIX": vix, "^VIX3M": 18.0, "^SPX": 100 * np.exp(np.cumsum(0.01 * rng.standard_normal(1500))),
                          "HYG": np.linspace(80, 90, 1500), "IEF": 100.0}, index=idx)
    tue = pd.date_range(idx[0], idx[-1], freq="W-TUE")
    cf = pd.DataFrame(dict(date=tue, code="1170E1", oi=100.0, lev_money_positions_long=10.0,
                           lev_money_positions_short=np.arange(len(tue)) % 50 + 10.0))
    fred = {"BAA10Y": pd.Series(np.linspace(1, 3, 1500), index=idx)}
    P = VS.panel(fred, close, None, cf)
    assert {"^VIX", "vix_term", "vrp", "hyg_ief", "BAA10Y", "vx_lev_net"} <= set(P)
    # Tuesday's positions are not known before the weekend
    t = tue[30]
    want = -float(cf["lev_money_positions_short"].iloc[30] - 10)
    assert P["vx_lev_net"].asof(t + pd.Timedelta(days=3)) != want and P["vx_lev_net"].asof(t + pd.Timedelta(days=6)) == want
    G = VS.gauges(P, fred, close, None, cf).set_index("key")
    assert G.loc["hyg_ief", "stress_pct"] < 0.05 and G.loc["hyg_ief", "zone"] == "calm"        # rising = calm
    assert G.loc["BAA10Y", "stress_pct"] == 1.0 and G.loc["BAA10Y", "zone"] == "stress"
    assert G.loc["vrp", "zone"] == ""
    ev = VS.events(vix, "spike", 0.4, 5)
    E, n = VS.event_study(ev, P)
    assert E.loc[5, "^VIX"] > E.loc[-5, "^VIX"] + 1 and n["^VIX"] <= len(ev)
    assert VS.panel({}, pd.DataFrame()).empty


def _stress_page():
    import pandas as pd
    import qts.gui.panels_market as PM
    from qts.gui import volstress as VS
    from tests.test_volstress import _spiky, _vx
    vix, warn, noise = _spiky(2500)
    close = pd.DataFrame({"^VIX": vix, "^VIX3M": 18.0 + 0.1 * noise, "^SPX": 100 + warn.cumsum() * 0.01,
                          "HYG": 80 + noise, "IEF": 100.0})
    vx = _vx()
    shift = vix.index[-1] - vx["date"].max()
    vx = vx.assign(date=vx["date"] + shift, expiry=vx["expiry"] + shift)
    P = VS.panel({}, close, vx)
    PM._refresh_line = lambda parts, label: []
    PM._stress_stamp = lambda: "test"
    PM._stress_data = lambda stamp: (P, VS.gauges(P, {}, close, vx), vix, close["^SPX"], vx)
    PM.stress_view(None)


def test_stress_view_renders_spikes_and_crashes():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_function(_stress_page, default_timeout=60).run()
    assert not at.exception, at.exception
    assert [t.label for t in at.tabs] == ["Now", "VIX futures curve", "Past spikes & crashes", "Did anything move first?"]
    at.selectbox(key="vs-ev-k").select("crash")
    at.selectbox(key="vs-le-k").select("crash").run()
    assert not at.exception, at.exception
    assert any("dependable" in m.value or "held up" in m.value for m in at.markdown)
