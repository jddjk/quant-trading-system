"""Ticker links / names, the all-stock screen and the research catalog behind the dashboard."""
import numpy as np
import pandas as pd

from qts.gui import research as RS
from qts.gui import tickers as TK
from qts.research import stock_screen as SS


def _fake_maps(monkeypatch):
    names = {"AAPL": "Apple Inc.", "BRK-B": "Berkshire Hathaway Inc.", "SPY": "SPDR S&P 500 ETF Trust",
             "TQQQ": "ProShares UltraPro QQQ"}
    ex = {"AAPL": "Q", "BRK-B": "N", "SPY": "P", "TQQQ": "Q"}
    monkeypatch.setattr(TK, "_maps", lambda: (names, ex))


def test_clean_name():
    assert TK.clean_name("Apple Inc. - Common Stock") == "Apple Inc."
    assert TK.clean_name("Alphabet Inc. - Class A Common Stock") == "Alphabet Inc."
    assert TK.clean_name("SPDR S&P 500 ETF Trust") == "SPDR S&P 500 ETF Trust"


def test_tradingview_symbols(monkeypatch):
    _fake_maps(monkeypatch)
    assert TK.tv_symbol("AAPL") == "NASDAQ:AAPL"
    assert TK.tv_symbol("BRK-B") == "NYSE:BRK.B"
    assert TK.tv_symbol("SPY") == "AMEX:SPY"
    assert TK.tv_symbol("^VIX") == "TVC:VIX"
    assert TK.tv_symbol("ZZZZ") == "ZZZZ"                   # unknown: TradingView resolves it
    assert TK.tv_url("AAPL").endswith("symbol=NASDAQ%3AAAPL")
    w = TK.tv_widget("TQQQ")
    assert '"symbol": "NASDAQ:TQQQ"' in w and "embed-widget-advanced-chart.js" in w


def test_html_table_links_names_and_format(monkeypatch):
    _fake_maps(monkeypatch)
    df = pd.DataFrame({"rank": [1, 2], "ticker": ["AAPL", "BRK-B"], "weight": [0.05, np.nan],
                       "why": ["<b>x</b>", "y"]})
    h = TK.html_table(df, {"weight": "{:.1%}"})
    assert 'title="Apple Inc. | open the chart on TradingView"' in h
    assert "NYSE%3ABRK.B" in h and 'data-t="BRK-B"' in h
    assert "5.0%" in h and ">-<" in h                       # formatted, NaN shown as '-'
    assert "&lt;b&gt;x&lt;/b&gt;" in h                      # cell text is escaped
    assert 'data-v="0.05"' in h                             # raw value kept for sorting
    assert "oninput" not in h                               # inline handlers are stripped by st.html


def _screen(tmp_path):
    rng = np.random.default_rng(0)
    n = 30
    s = pd.DataFrame({"month": "2026-11", "ticker": [f"T{i}" for i in range(n)], "cik": np.arange(n),
                      "mcap": rng.uniform(3e8, 1e11, n), "value": rng.uniform(0, 1, n),
                      "quality": rng.uniform(0, 1, n), "mom": rng.normal(0, 0.3, n), "ebit_ev": 0.08,
                      "fcf_p": 0.05, "e_p": 0.06, "b_m": 0.5, "f_score": 6.0, "z2": 2.0, "int_cover": 5.0,
                      "sic": 3674.0, "company": "X"})
    for f in SS.FLAGS:
        s[f] = 0.0
    s.loc[0, ["distress", "filing", "momentum"]] = 1.0
    s["trap"] = s[SS.FLAGS].sum(axis=1)
    p = tmp_path / "screen.parquet"
    s.to_parquet(p)
    return p


def test_stock_screen_ranks_and_reasons(tmp_path):
    S = SS.load(_screen(tmp_path))
    assert list(S["rank"]) == list(range(1, 31)) and S["value"].is_monotonic_decreasing
    trap = S[S["ticker"] == "T0"].iloc[0]
    assert trap["verdict"].startswith("value-trap risk (3")
    assert "distress zone" in trap["reasons"] and "filing trouble" in trap["reasons"]
    assert trap["warning_signs"] == "distress, filing, momentum"
    assert S.iloc[0]["verdict"] == "cheap, clean" and S.iloc[0]["sector"] == "Semiconductors & electronics"
    r = SS.lookup("t5", S)
    assert r["found"] and r["of"] == 30
    assert not SS.lookup("JPM", S)["found"]


def test_verdict_and_sector():
    assert SS.verdict(0.9, 1) == "cheap, clean"
    assert SS.verdict(0.9, 2) == "cheap, 2 warning signs"
    assert SS.verdict(0.1, 0) == "expensive"
    assert SS.verdict(0.5, 4).startswith("value-trap risk")
    assert SS.sector(7372) == "Software & IT services" and SS.sector(np.nan) == ""


def test_research_catalog(tmp_path):
    (tmp_path / "value").mkdir()
    (tmp_path / "value" / "A.md").write_text("# Value study\n\n![chart](c.png)\ntext", encoding="utf-8")
    (tmp_path / "value" / "c.png").write_bytes(b"\x89PNG")
    (tmp_path / "value" / "t.csv").write_text("ticker,x\nAAPL,1\n")
    (tmp_path / "runs").mkdir()
    (tmp_path / "runs" / "skip.md").write_text("# no")
    c = RS.catalog(tmp_path)
    assert list(c["file"]) == ["value/A.md"] and c.iloc[0]["title"] == "Value study"
    assert c.iloc[0]["topic"] == "Value investing" and c.iloc[0]["tables"] == 1
    kinds = [k for k, _ in RS.pieces(tmp_path / "value" / "A.md")]
    assert kinds == ["md", "img", "md"]


def test_models_catalog():
    from qts.gui import models as MD
    assert MD.family("v7_adaptive_fee")[0] == "v7 (fee-aware)"
    assert MD.family("macro_trend_tqqq")[0] == "Macro leveraged ETFs"
    c = MD.catalog()
    from qts.strategies import registry as R
    assert set(c["strategy"]) == set(R.names())
    r = c.set_index("strategy")
    assert r.loc["v5_deep_ens_220", "leveraged"] and not r.loc["v5_deep_100", "leveraged"]
    assert r.loc["v7_deep_fee", "fee_aware"]
    assert (c["description"].str.len() > 10).all()
    bt = MD.backtests()
    assert "v8_mix_stocks_tqqq" in bt.index                  # mix names mapped to registered names


def test_desktop_commands(tmp_path):
    from qts import desktop as DK
    cmd = DK.server_cmd(8599)
    assert cmd[1:4] == ["-m", "streamlit", "run"] and cmd[4].endswith("app.py") and "8599" in cmd
    assert DK._q("it's") == "'it''s'"                        # PowerShell single-quote escaping
    p = DK.icon(tmp_path / "x.ico")
    assert p.exists() and p.stat().st_size > 0


def test_treemap_areas_and_bounds():
    import numpy as np
    from qts.gui import heatmap as HM
    r = HM.squarify([6, 6, 4, 3, 2, 2, 1], 0, 0, 6, 4)
    areas = [(x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in r]
    assert np.allclose(areas, [6, 6, 4, 3, 2, 2, 1])
    assert all(0 <= x0 <= x1 <= 6 + 1e-9 and 0 <= y0 <= y1 <= 4 + 1e-9 for x0, y0, x1, y1 in r)
    df = pd.DataFrame(dict(ticker=list("ABCDE"), group=["x", "x", "y", "y", "z"], size=[5, 3, 4, 0, 2],
                           value=[0.1, -0.1, 0.0, 0.2, 0.05]))
    t = HM.treemap(df, "group", "size")
    assert set(t["ticker"]) == {"A", "B", "C", "E"}                  # zero size dropped
    for _, row in t.iterrows():                                        # each block inside its group frame
        assert row.gx0 - 1e-9 <= row.x0 <= row.x1 <= row.gx1 + 1e-9
        assert row.gy0 - 1e-9 <= row.y0 <= row.y1 <= row.gy1 + 1e-9
    HM.chart(t, "value")                                               # builds an Altair spec
    h = HM.tv_heatmap("SPX500", "Perf.W", "dark", 600)
    assert "embed-widget-stock-heatmap.js" in h and '"blockColor": "Perf.W"' in h


def test_extra_rank_cache_and_reader(tmp_path, monkeypatch):
    import json
    from qts.gui import ticker_info as TI
    from qts.paper import extra_rank as XR
    monkeypatch.setattr(XR, "OUT", tmp_path)
    assert TI.extra_ranks("ZZZ")[1] is None
    (tmp_path / "ZZZ.json").write_text(json.dumps({"as_of": "2026-12-18", "generated": "2026-12-19T00:00:00+00:00",
        "strategies": {"v5_deep_100": {"found": True, "rank": 7, "of": 101, "p_top": 0.3, "p_bottom": 0.1,
                                       "mu": 0.01, "cvar": 0.1, "weight": 0.0, "signals": "x"},
                       "base_regime_qqq": {"found": False, "why": "no ranking"}}}))
    X, meta = TI.extra_ranks("zzz")
    assert meta["as_of"] == "2026-12-18" and len(X) == 2
    assert int(X.loc[X["strategy"] == "v5_deep_100", "rank"].iloc[0]) == 7
    assert not XR.running("ZZZ")
    (tmp_path / "ZZZ.running").write_text("x")
    assert XR.running("ZZZ")


def test_service_status_and_autopilot_detection(tmp_path, monkeypatch):
    from qts import service as SV
    monkeypatch.setattr(SV, "LOCK", tmp_path / "service.json")
    assert SV.status() is None
    (tmp_path / "service.json").write_text('{"pid": 999999999, "started": "x", "models": []}')
    assert SV.status() is None                                         # stale lock: process gone
    assert isinstance(SV.other_autopilots(), list)
    assert SV.models()                                                 # default list when unset


def test_battery_check_never_raises():
    from qts.autopilot import on_battery
    assert on_battery() in (True, False)


def test_search_resolves_names_and_rejects_junk():
    from qts.gui import tickers as TK
    nm = {"NVDA": "NVIDIA Corporation", "AAPL": "Apple Inc.", "APLE": "Apple Hospitality REIT, Inc.",
          "SM": "SM Energy Company", "BRK-B": "Berkshire Hathaway Inc."}
    assert TK.resolve("nvidia", nm) == "NVDA"
    assert TK.resolve("apple", nm) == "AAPL"                  # shortest matching name first
    assert TK.resolve("/sm energy", nm) == "SM"
    assert TK.resolve("brk.b", nm) == "BRK-B"
    assert TK.resolve("hathaway", nm) == "BRK-B"              # word inside the name
    assert TK.resolve("zzzz", nm) == "ZZZZ"                   # unknown but ticker-like: kept
    assert TK.resolve("foo bar baz", nm) == "" and TK.resolve("", nm) == ""


def test_best_strategy_after_fees():
    from qts.gui.models import best_strategy
    assert best_strategy(["v5_deep_100", "v7_adaptive_fee", "v5_deep_ens_100"]) == "v7_adaptive_fee"
    assert best_strategy(["v5_deep_100", "v5_deep_ens_100"]) == "v5_deep_ens_100"
    assert best_strategy([]) == "v7_adaptive_fee"


def test_fund_leverage_and_single_stock_from_name():
    from qts.gui import funds as FU
    assert FU.leverage_from_name("Direxion Daily Semiconductor Bull 3X Shares") == 3
    assert FU.leverage_from_name("Direxion Daily Semiconductor Bear 3X Shares") == -3
    assert FU.leverage_from_name("ProShares UltraPro Short QQQ") == -3
    assert FU.leverage_from_name("ProShares UltraShort S&P500") == -2
    assert FU.leverage_from_name("ProShares Ultra QQQ") == 2
    assert FU.leverage_from_name("ProShares Short S&P500") == -1
    assert FU.leverage_from_name("iShares Short Treasury Bond ETF") is None      # not an inverse fund
    assert FU.leverage_from_name("iPath Series B S&P 500 VIX Short-Term Futures ETN") is None
    assert FU.leverage_from_name("SPDR S&P 500 ETF Trust") is None
    nm = {"NVDA": "NVIDIA", "TSLA": "Tesla", "MSTR": "Strategy", "NVDL": "x", "TSLL": "x"}
    assert FU.stock_from_name("GraniteShares 2x Long NVDA Daily ETF", "NVDL", nm) == "NVDA"
    assert FU.stock_from_name("Direxion Daily TSLA Bull 2X Shares", "TSLL", nm) == "TSLA"
    assert FU.stock_from_name("Defiance Daily Target 2X Long MSTR ETF", "MSTX", nm) == "MSTR"
    assert FU.stock_from_name("Direxion Daily Semiconductor Bull 3X Shares", "SOXL", nm) is None


def test_fund_look_through_follows_the_underlying(tmp_path, monkeypatch):
    from qts.gui import funds as FU
    names = {"SOXL": "Direxion Daily Semiconductor Bull 3X ETF", "SOXX": "iShares Semiconductor ETF",
             "NVDL": "GraniteShares 2x Long NVDA Daily ETF", "NVDA": "NVIDIA Corporation", "AAPL": "Apple Inc.",
             "GDXU": "MicroSectors Gold Miners 3X Leveraged ETN", "GDX": "VanEck Gold Miners ETF",
             "VXX": "iPath Series B S&P 500 VIX Short-Term Futures ETN", "QQQ": "Invesco QQQ Trust"}
    flags = {"SOXL": "Y", "SOXX": "Y", "NVDL": "Y", "NVDA": "N", "AAPL": "N", "GDXU": "Y", "GDX": "Y", "VXX": "N",
             "QQQ": "Y"}
    calls = []
    fake = {"SOXL": [dict(ticker="DREYFUS", name="Dreyfus Govt Cash Mgmt", weight=0.4)],
            "SOXX": [dict(ticker="NVDA", name="NVIDIA", weight=0.09), dict(ticker="AVGO", name="Broadcom", weight=0.08)],
            "GDX": [dict(ticker="NEM", name="Newmont", weight=0.11)],
            "GDXU": [dict(ticker="GDX", name="VanEck Gold Miners", weight=0.78),
                     dict(ticker="GDXJ", name="VanEck Junior", weight=0.22)]}

    def yahoo(t):
        calls.append(t)
        return dict(holdings=fake.get(t, []), n_total=None, source="fake", as_of="", sectors={}, assets={})
    monkeypatch.setattr(FU, "_yahoo", yahoo)
    monkeypatch.setattr(FU, "_ssga", lambda t: None)
    monkeypatch.setattr(FU, "CACHE", tmp_path)

    c = FU.look_through("SOXL", names, flags)                    # leveraged catalog -> SOXX's holdings
    assert c["fund"] and c["leverage"] == 3 and c["underlying"] == "SOXX" and c["rows_from"] == "SOXX"
    assert [r["ticker"] for r in c["rows"]] == ["NVDA", "AVGO"] and abs(c["rows"][0]["exposure"] - 0.27) < 1e-9
    assert "swaps" in c["note"]
    c = FU.look_through("SOXS", names | {"SOXS": "Direxion Daily Semiconductor Bear 3X ETF"}, flags | {"SOXS": "Y"})
    assert c["leverage"] == -3 and c["rows"][0]["exposure"] < 0
    c = FU.look_through("NVDL", names, flags)                    # single stock, from the name
    assert c["underlying"] == "NVDA" and c["rows"] == [dict(ticker="NVDA", name="NVIDIA Corporation", weight=1.0,
                                                            exposure=2.0)]
    c = FU.look_through("GDXU", names, flags)                    # ETN holding another ETF -> that ETF's holdings
    assert c["wrapper"] == "ETN" and c["underlying"] == "GDX" and c["rows"][0]["ticker"] == "NEM"
    c = FU.look_through("VXX", names, flags)                     # ETN not flagged as ETF in the directory
    assert c["fund"] and c["wrapper"] == "ETN" and c["underlying"] == "^VIX"
    c = FU.look_through("QQQ", names, flags)                     # plain index fund: its own holdings, no exposure
    assert c["underlying"] is None and c["rows_from"] == "QQQ"
    assert FU.look_through("AAPL", names, flags)["fund"] is False
    n = len(calls)
    FU.look_through("SOXL", names, flags)                        # cached for a day
    assert len(calls) == n


def test_tv_symbol_for_foreign_and_crypto():
    assert TK.tv_symbol("AEM.TO") == "TSX:AEM" and TK.tv_symbol("0700.HK") == "HKEX:700"
    assert TK.tv_symbol("BTC-USD") == "BITSTAMP:BTCUSD"


def test_extra_rank_levels_queue_and_fund_conflicts(tmp_path, monkeypatch):
    import json
    import math
    from qts.data.base import Panel
    from qts.paper import extra_rank as XR
    lv = XR.levels(100.0, 0.02, 0.1, 0.25, 0.01)                 # same formulas as qts.paper.preview
    assert lv["target_20d"] == 103.0 and lv["entry_limit"] == 100.2 and lv["bad_case_20d"] == 75.0
    assert lv["good_case_20d"] == round(100 * math.exp(0.03 + 0.128), 2) and lv["expected_20d"] == 0.03
    assert XR.levels(float("nan"), 0.02, 0.1, 0.25, 0.01)["target_20d"] is None

    monkeypatch.setattr(XR, "OUT", tmp_path)
    monkeypatch.setattr(XR, "WORKER", tmp_path / "_worker.json")
    (tmp_path / "AAA.queued").write_text(json.dumps(["s1", "s2"]))
    (tmp_path / "BBB.queued").write_text(json.dumps(["s2", "s3"]))
    assert XR.queued("AAA") and not XR.started("AAA")
    t, s = XR.take_queue()
    assert sorted(t) == ["AAA", "BBB"] and sorted(s) == ["s1", "s2", "s3"]
    assert XR.started("AAA") and XR.running("AAA") and not XR.queued("AAA")
    assert not XR.worker_alive()

    idx = pd.date_range("2026-01-01", periods=3)
    def panel(cols):
        f = pd.DataFrame(1.0, index=idx, columns=cols)
        return Panel(**{k: f.copy() for k in Panel.FIELDS})
    class MD:
        stocks, bonds, extra = panel(["AAPL"]), panel(["SHY", "TLT"]), panel(["SOXL", "TQQQ"])
    assert XR.conflicts(MD, ["SOXL", "PLUG", "TLT", "AAPL"]) == {"SOXL", "TLT"}
    assert list(XR._without(MD.extra, ["SOXL"]).close.columns) == ["TQQQ"]
    assert XR._without(MD.extra, ["PLUG"]) is MD.extra


def test_candidate_rows_get_price_levels():
    from qts.gui import ticker_info as TI
    df = pd.DataFrame([dict(strategy="a", rank=5, mu=0.02, sigma_h=0.1, cvar=0.2, price=None, target_20d=None,
                            good_case_20d=None, bad_case_20d=None, entry_limit=None, expected_20d=None)])
    assert TI.fill_levels(df)["target_20d"].isna().all()           # no price anywhere: left empty
    out = TI.fill_levels(df, price=50.0)
    assert out["price"].iloc[0] == 50.0                            # mu + the list's drift (clipped to -2%..+3%)
    assert 50 * (1 + 0.02 - 0.02) - 0.01 <= out["target_20d"].iloc[0] <= 50 * (1 + 0.02 + 0.03) + 0.01


def test_outside_ticker_is_never_called_selected():
    from qts.gui import ticker_info as TI
    for r, w in ((3, 0.025), (8, 0.0), (80, float("nan"))):
        v = TI.outside_verdict(r, w)
        assert v.startswith("never bought") and "selected" not in v and "hold" not in v
    assert "2.5%" in TI.outside_verdict(3, 0.025)


def test_rankings_show_the_score_behind_the_rank(tmp_path, monkeypatch):
    from qts.gui import ticker_info as TI
    from qts.paper import lookup as LK
    d = tmp_path / "previews" / "m"
    d.mkdir(parents=True)
    pd.DataFrame(dict(ticker=["ZS", "ON"], as_of_close="2026-12-31", mu=[0.013, 0.021], cvar=0.2, G=[2.3, 1.1],
                      alpha=[0.032, 0.029], p_top=0.2, p_bottom=0.1, sigma_h=0.2, rank=[1, 2], signals="x",
                      would_hold_weight=[0.05, 0.0], price=10.0, target_20d=10.2)).to_csv(d / "latest.csv", index=False)
    monkeypatch.setattr(LK, "ROOT", tmp_path)
    monkeypatch.setattr(TI, "ROOT", tmp_path)
    monkeypatch.setattr(TI, "PAPER_DIR", tmp_path / "none")
    R, _ = TI.full_model_ranking("m")
    assert list(R["ticker"]) == ["ZS", "ON"] and R["score"].is_monotonic_decreasing
    assert not R["mu"].is_monotonic_decreasing                # the expected return alone does not explain the rank
    assert list(R["upside/downside"]) == [2.3, 1.1]
    assert TI.model_ranks("ON")["alpha"].iloc[0] == 0.029
