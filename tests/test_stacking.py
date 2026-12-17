"""Signal stacking must only learn from labels that were observable at decision time."""
import numpy as np
import pandas as pd

from qts.research.panel import ResearchPanel
from qts.research.stacking import ICBook, RidgeStacker, Spec, composite, targets_at


def _panel(n_days=400, n_names=30, H=5, seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2020-01-01", periods=n_days)
    names = [f"S{i}" for i in range(n_names)]
    opens = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.02, (n_days, n_names)), axis=0)), dates, names)
    fwd = opens.shift(-(H + 1)) / opens.shift(-1) - 1
    fwd_ex = fwd.sub(fwd.mean(axis=1), axis=0)
    good = (fwd_ex.rank(axis=1, pct=True) * 2 - 1 + rng.normal(0, 0.8, (n_days, n_names)))   # informative, noisy
    noise = pd.DataFrame(rng.uniform(-1, 1, (n_days, n_names)), dates, names)
    reg = pd.Series("bull", index=dates)
    return ResearchPanel(dates, names, {"good": good, "noise": noise}, pd.DataFrame(index=dates), reg, opens,
                         opens.pct_change().rolling(20).std(), {H: fwd}, {H: fwd_ex}, pd.DataFrame(index=dates))


def test_ic_book_uses_only_matured_labels():
    H = 5
    P = _panel(H=H)
    book = ICBook(P, H, ["good", "noise"])
    d = P.dates[300]
    m = book._matured(d, 10_000)
    assert m.index.max() == P.dates[300 - H - 1]          # label of that day ends at today's open
    # tampering with labels that are not yet observable must not change today's weights
    w0 = book.weights_ic(d)
    P.fwd_ex[H].iloc[300 - H:] = np.random.default_rng(1).normal(size=P.fwd_ex[H].iloc[300 - H:].shape)
    book2 = ICBook(P, H, ["good", "noise"])
    pd.testing.assert_series_equal(w0, book2.weights_ic(d))


def test_stacker_learns_the_informative_signal_and_tilt_is_long_only():
    H = 5
    P = _panel(H=H)
    book = ICBook(P, H, ["good", "noise"])
    d = P.dates[350]
    w = book.weights_ic(d)
    assert w["good"] > 5 * abs(w["noise"])
    ridge = RidgeStacker(P, H, ["good", "noise"], window=300)
    b = ridge.weights(d)
    assert b["good"] > 5 * abs(b["noise"])
    score = composite(P, d, w)
    tgt, held = targets_at(Spec("t", weighting="tilt", H=H), P, d, score, [], P.open_.pct_change())
    assert all(v >= 0 for v in tgt.values()) and abs(sum(tgt.values()) - 1) < 1e-9
