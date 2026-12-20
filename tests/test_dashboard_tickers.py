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
