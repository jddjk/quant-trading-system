import pandas as pd
import pytest

from qts.paper import lookup as L


@pytest.fixture
def prev(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "ROOT", tmp_path)
    monkeypatch.setattr(L, "PAPER_DIR", tmp_path / "paper")
    d = tmp_path / "previews" / "s"
    d.mkdir(parents=True)
    pd.DataFrame({"ticker": ["NVDA", "AMD", "KO", "SHY"], "as_of_close": "2026-11-09", "rank": [1, 2, 3, 4],
                  "p_top": [0.45, 0.30, 0.10, 0.0], "p_bottom": [0.10, 0.20, 0.35, 0.0], "mu": [0.03, 0.01, -0.02, 0],
                  "cvar": [0.12, 0.10, 0.06, 0], "sigma_h": [0.12, 0.10, 0.05, 0.01], "signals": ["a", "b", "c", ""],
                  "would_hold_weight": [0.5, 0.3, 0.0, 0.2]}).to_csv(d / "latest.csv", index=False)
    return d


def test_lookup_found_and_not_found(prev):
    r = L.lookup("nvda", "s")
    assert r["found"] and r["rank"] == 1 and r["lean"].startswith("leans up") and r["verdict"].startswith("selected")
    assert r["low"] == pytest.approx(0.03 - 1.28 * 0.12)
    assert L.lookup("KO", "s")["lean"].startswith("leans down")
    assert "not in the model's stock list" in L.lookup("ZZZZ", "s")["why"]


def test_what_if_scales_shares_not_weights(prev):
    px = {"NVDA": 100.0, "AMD": 50.0, "KO": 60.0}
    a, ma = L.what_if(10_000, "s", px, reserve=0.0)
    b, mb = L.what_if(100_000, "s", px, reserve=0.0)
    assert list(a.ticker) == list(b.ticker)
    assert b.set_index("ticker").loc["NVDA", "shares"] == pytest.approx(10 * a.set_index("ticker").loc["NVDA", "shares"])
    assert ma["cash"] == pytest.approx(2_000)                   # SHY weight stays cash
    w, _ = L.what_if(150, "s", px, fractional=False, reserve=0.0)
    assert w.set_index("ticker").loc["NVDA", "shares"] == 0     # too small for one whole share
    t, _ = L.what_if(10_000, "s", px, held={"KO": 5, "NVDA": 10}, reserve=0.0)
    t = t.set_index("ticker")
    assert t.loc["KO", "trade"] == -5 and t.loc["NVDA", "trade"] == pytest.approx(40)
