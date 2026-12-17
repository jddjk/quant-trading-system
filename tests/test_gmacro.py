"""Global-macro research: point-in-time alignment, no label leakage in the online learners, option maths."""
import math

import numpy as np
import pandas as pd

from qts.gmacro import learners as L
from qts.gmacro.data import pit
from qts.gmacro.options import bs_greeks, bs_price, implied_vol, putwrite
from qts.gmacro.portfolio import targets


def test_pit_hides_values_until_published():
    obs = pd.Series([1.0, 2.0], index=pd.to_datetime(["2020-01-01", "2020-02-01"]))   # monthly, stamped on the 1st
    dates = pd.bdate_range("2020-01-01", "2020-03-31")
    s = pit(obs, 45, dates)
    assert s.loc[:"2020-02-14"].isna().all()                   # 2020-01-01 + 45 days = 2020-02-15
    assert s.loc["2020-02-17"] == 1.0
    assert s.loc["2020-03-17"] == 2.0                          # 2020-02-01 + 45 days = 2020-03-17


def _grid(n=420, A=10, F=5, H=20, seed=1):
    rng = np.random.default_rng(seed)
    Z = rng.standard_normal((n, F))
    Y = 0.02 * Z[:, [0]] * np.linspace(-1, 1, A) + 0.03 * rng.standard_normal((n, A))
    Y[-(math.ceil((H + 1) / L.STEP)):] = np.nan                  # the most recent labels are not realised yet
    vol = np.full((n, A), 0.15)
    return L.Grid(pd.bdate_range("2005-01-03", periods=n, freq="W-MON"), [f"A{i}" for i in range(A)], Z,
                  [f"f{i}" for i in range(F)], rng.standard_normal((n, A, 4)) * 0.1, ["mom12_1", "mom3", "trend200", "rev5"],
                  Y, vol, np.ones((n, A), bool), H)


def test_learners_ignore_labels_that_are_not_yet_realised():
    g = _grid()
    i = 330
    tampered = L.Grid(**{**g.__dict__, "Y": g.Y.copy()})
    tampered.Y[i - g.gap + 1:] = 99.0                             # labels not realised at row i
    for fn in (lambda x: L.ridge(x, refit=1), lambda x: L.knn(x, refit=1), lambda x: L.tsic(x, refit=1),
               lambda x: L.cluster(x, refit=1)):
        a, b = fn(g), fn(tampered)
        assert np.allclose(a[: i + 1], b[: i + 1], equal_nan=True)


def test_ridge_learns_the_planted_macro_signal():
    g = _grid(n=600)
    fc = L.ridge(g)
    ic = L.realised_ic(g, fc)
    assert np.nanmean(ic[300:]) > 0.15                          # a pure-noise forecast would average ~0


def test_targets_are_long_only_and_fully_invested():
    g = _grid()
    sc = L.csz(g.Z[:, [0]] * np.linspace(-1, 1, 10), g.elig)
    for kw in (dict(tilt=1.0), dict(topk=3), dict(tilt=2.0, cash=True)):
        t = targets(g, sc, 20, live="2008-01-01", **kw)
        assert (t.to_numpy() >= 0).all() and np.allclose(t.sum(axis=1), 1.0)


def test_black_scholes_parity_iv_and_delta():
    S, K, T, r, v = 100.0, 95.0, 45 / 365, 0.03, 0.25
    c, p = float(bs_price(S, K, T, r, v, "c")), float(bs_price(S, K, T, r, v, "p"))
    assert abs((c - p) - (S - K * math.exp(-r * T))) < 1e-10
    assert abs(implied_vol(p, S, K, T, r, "p") - v) < 1e-6
    h = 1e-3
    fd = (float(bs_price(S + h, K, T, r, v, "p")) - float(bs_price(S - h, K, T, r, v, "p"))) / (2 * h)
    assert abs(float(bs_greeks(S, K, T, r, v, "p")["delta"]) - fd) < 1e-5


def test_putwrite_without_exposure_earns_tbills():
    d = pd.bdate_range("2010-01-01", periods=300)
    spx = pd.Series(np.linspace(100, 130, 300), d)
    vix = pd.Series(20.0, d)
    rf = pd.Series(0.02, d)
    flat = putwrite(spx, vix, rf, exposure=pd.Series(0.0, d), start="2010-01-01")
    assert abs(flat.nav.iloc[-1] - (1 + 0.02 / 252) ** 299) < 1e-9
    full = putwrite(spx, vix, rf, start="2010-01-01")          # rising market: puts expire worthless
    assert full.nav.iloc[-1] > flat.nav.iloc[-1] * 1.05
