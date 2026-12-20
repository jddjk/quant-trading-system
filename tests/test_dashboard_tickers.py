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
    assert "NYSE%3ABRK.B" in h and 'href="?t=BRK-B"' in h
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
