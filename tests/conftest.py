import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

os.environ["QTS_OFFLINE"] = "1"
os.environ["QTS_DETERMINISTIC"] = "1"   # LightGBM bit-reproducible across CI machines   # deterministic tests: no network data inside strategies
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qts.data.base import Panel  # noqa: E402
from qts.data.store import MarketData  # noqa: E402
from qts.universe import UNIVERSE  # noqa: E402


def _panel(tickers, n, seed, start=100.0, vol=0.02):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2015-01-01", periods=n)
    r = rng.normal(0.0003, vol, size=(n, len(tickers)))
    c = pd.DataFrame(start * np.exp(np.cumsum(r, 0)), idx, tickers)
    o = c.shift(1).fillna(c) * (1 + rng.normal(0, 0.003, c.shape))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.005, c.shape)))
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.005, c.shape)))
    v = pd.DataFrame(rng.lognormal(14, 0.3, c.shape), idx, tickers)
    z = c * 0.0
    return Panel(o, h, l, c, v, o, c, z, z)


@pytest.fixture(scope="session")
def synth_md():
    n = 700
    stocks = _panel(UNIVERSE[:30], n, 1)
    bonds = _panel(["SHY", "IEF", "TLT", "LQD"], n, 2, vol=0.004)
    ctx = _panel(["SPY", "QQQ", "^VIX", "^VIX3M", "HYG", "IEF"], n, 3, vol=0.01)
    ctx.close["^VIX"] = 15 + 5 * np.abs(np.sin(np.arange(n) / 50))
    ctx.close["^VIX3M"] = 18.0
    macro = pd.DataFrame({"T10Y2Y": 0.5, "DGS10": 3.0}, index=stocks.close.index)
    return MarketData(stocks, bonds, ctx, macro)
