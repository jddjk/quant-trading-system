import numpy as np
import pandas as pd
import pytest

from qts.letf_screen import model as M
from qts.letf_screen.catalog import CATALOG, PRODUCTS


def test_catalog_covers_2x_3x_inverse():
    levs = {m["leverage"] for m in PRODUCTS.values()}
    assert {2, 3, -2, -3} <= levs and len(PRODUCTS) >= 60
    assert all(u in CATALOG for u in (m["underlying"] for m in PRODUCTS.values()))


def test_product_return_decay():
    # flat index, 30% vol, one year: 3x and -3x both lose to decay; -3x loses more (L(L-1)/2 = 6 vs 3)
    up3 = M.product_log_return(0.0, 3, 0.30, 252, 0.0)
    inv3 = M.product_log_return(0.0, -3, 0.30, 252, 0.0)
    assert up3 < 0 and inv3 < up3
    assert M.product_log_return(0.10, 1, 0.2, 252, 0.0) == pytest.approx(0.10 - M.FEE)


def _px(n=2600, seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2010-01-01", periods=n)
    cols = {}
    for k, u in enumerate(("SPY", "QQQ", "TLT")):
        drift = (0.0006, 0.0004, -0.0001)[k]
        cols[u] = 100 * np.exp(np.cumsum(rng.normal(drift, 0.012, n)))
    px = pd.DataFrame(cols, index=idx)
    for p, m in PRODUCTS.items():
        if m["underlying"] in px:
            px[p] = 50.0
    px["^IRX"] = 3.0
    return px


def test_states_excursions_are_consistent():
    px = _px()
    st = M.states(px, pd.Series("reflation", index=px.index))
    up = st[st["up"]]
    assert (up["ext"] >= -1e-12).all()                        # uptrend: further peak never below today
    dn = st[~st["up"]]
    assert (dn["ext"] <= 1e-12).all()                         # downtrend: further trough never above today
    assert (st["t_ext"] <= st["rem_days"]).all()


def test_screen_shortlist_rules():
    px = _px()
    data = dict(px=px, rf=px["^IRX"] / 100, regime=pd.Series("reflation", index=px.index))
    data["_states"] = M.states(px, data["regime"])
    df = M.screen(data)
    assert set(df["ticker"]) <= set(PRODUCTS) and len(df) > 5
    sl = df[df["shortlist"]]
    assert (sl["leverage"] > 0).all() and sl["favourable"].all() and (sl["exp_1m"] > 0).all()
    assert list(df["rank"]) == list(range(1, len(df) + 1))
    fav = df[df["favourable"]].iloc[0]
    assert fav["target_bear"] < fav["price"] < fav["target_bull"]          # aligned: bear = trend break below
    inv = df[df["leverage"] < 0].iloc[0]
    assert inv["note"].startswith("inverse")
