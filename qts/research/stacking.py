"""Online signal stacking: combine many weak signals with weights learned only from matured labels.

A label of horizon H for date s (open s+1 -> open s+1+H) is observable at the close of s+H+1, so the weights
used at decision position p only see IC / regression data from positions <= p-H-1 (`_matured`).

Stackers (all adaptive, re-estimated at every decision):
  ic        trailing ICIR weights (mean/std of each signal's daily rank IC over `window` days)
  ic_regime same, but measured only on past days in the current market state (bull / transition / shock),
            shrunk toward the unconditional weights by the amount of conditional history
  ridge     pooled cross-sectional ridge regression of rank-normal forward returns on all signals
  hedge     exponentially weighted (half-life) IC, a multiplicative-weights style learner
Single-signal and equal-weight baselines are included for reference.

Portfolio rules: top-k (equal or inverse-vol), optional hysteresis band, fixed interval or event-driven
rebalancing, optional portfolio vol target (rest in SHY).
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

from .panel import ResearchPanel, row_rank_corr

STATES = ("bull", "transition", "shock")


# ------------------------------------------------------------------ signal IC history
class ICBook:
    """Daily rank-IC of every signal for one horizon, plus helpers that respect label maturity."""

    def __init__(self, P: ResearchPanel, H: int, signals: list[str]):
        self.P, self.H, self.signals = P, H, signals
        self.ic = pd.DataFrame({s: row_rank_corr(P.sig[s], P.fwd_ex[H]) for s in signals})
        self.pos = {d: i for i, d in enumerate(P.dates)}

    def _matured(self, date, window: int) -> pd.DataFrame:
        p = self.pos[date]
        hi = p - self.H - 1
        lo = max(0, hi - window)
        return self.ic.iloc[lo:hi + 1] if hi > 0 else self.ic.iloc[0:0]

    def weights_ic(self, date, window: int = 756, min_t: float = 0.0) -> pd.Series:
        x = self._matured(date, window).dropna(how="all")
        if len(x) < 126:
            return pd.Series(0.0, index=self.signals)
        m, s = x.mean(), x.std().clip(lower=0.01)
        n_eff = len(x) / self.H                           # overlapping daily ICs -> ~independent samples
        t = m / s * np.sqrt(n_eff)
        w = (m / s).where(t.abs() >= min_t, 0.0)
        return w.fillna(0.0)

    def weights_hedge(self, date, half_life: int = 252, window: int = 1260) -> pd.Series:
        x = self._matured(date, window).dropna(how="all")
        if len(x) < 126:
            return pd.Series(0.0, index=self.signals)
        a = 1 - 0.5 ** (1 / half_life)
        m = x.ewm(alpha=a).mean().iloc[-1]
        s = x.ewm(alpha=a).std().iloc[-1].clip(lower=0.01)
        return (m / s).fillna(0.0)

    def weights_regime(self, date, state: str, window: int = 1260, k0: int = 250) -> pd.Series:
        x = self._matured(date, window)
        reg = self.P.regime.reindex(x.index)
        uncond = self.weights_ic(date, window)
        xs = x[reg == state].dropna(how="all")
        if len(xs) < 20:
            return uncond
        m, s = xs.mean(), x.std().clip(lower=0.01)
        cond = (m / s).fillna(0.0)
        lam = len(xs) / (len(xs) + k0)                    # more conditional history -> trust it more
        return lam * cond + (1 - lam) * uncond


def _zcs(df: pd.DataFrame) -> pd.DataFrame:
    return df.sub(df.mean(axis=1), axis=0).div(df.std(axis=1).replace(0, np.nan), axis=0)


def composite(P: ResearchPanel, date, w: pd.Series) -> pd.Series:
    """Weighted sum of the signals' cross-sectional ranks on `date` (signals already in [-1, 1])."""
    tot = None
    for s, wt in w.items():
        if wt == 0:
            continue
        v = P.sig[s].loc[date] * wt
        tot = v if tot is None else tot.add(v, fill_value=0.0)
    if tot is None:
        return pd.Series(dtype=float)
    elig = P.sig[w.index[0]].loc[date].notna()
    return tot.where(elig).dropna()


class RidgeStacker:
    """Pooled ridge of rank-normal forward excess returns on all signals, refit at each decision."""

    def __init__(self, P: ResearchPanel, H: int, signals: list[str], window: int = 756, step: int = 5,
                 lam: float = 50.0):
        self.P, self.H, self.signals, self.window, self.step, self.lam = P, H, signals, window, step, lam
        self.pos = {d: i for i, d in enumerate(P.dates)}
        y = P.fwd_ex[H].rank(axis=1, pct=True)
        self.y = (y - 0.5) * np.sqrt(12)                  # uniform -> unit variance
        self.cache: dict = {}

    def weights(self, date) -> pd.Series:
        if date not in self.cache:
            self.cache[date] = self._fit(date)
        return self.cache[date]

    def _fit(self, date) -> pd.Series:
        p = self.pos[date]
        hi = p - self.H - 1
        lo = max(0, hi - self.window)
        if hi - lo < 126:
            return pd.Series(0.0, index=self.signals)
        days = self.P.dates[lo:hi + 1:self.step]
        Y = self.y.loc[days].stack()
        Xs = pd.concat({s: self.P.sig[s].loc[days].stack() for s in self.signals}, axis=1).reindex(Y.index)
        ok = Xs.notna().all(axis=1) & Y.notna()
        X, yv = Xs[ok].to_numpy(), Y[ok].to_numpy()
        A = X.T @ X + self.lam * len(yv) / 1000 * np.eye(X.shape[1])
        b = np.linalg.solve(A, X.T @ yv)
        return pd.Series(b, index=self.signals)


# ------------------------------------------------------------------ experiment spec + runner
@dataclass(frozen=True)
class Spec:
    name: str
    stacker: str = "ic"             # ic | ic_regime | ridge | hedge | single:<signal> | equal:<a,b,c>
    H: int = 20                     # label horizon the weights are learned on
    every: int = 20                 # fixed rebalance interval (trading days); with event=True: max interval
    k: int = 15
    k_exit: int = 0                 # >k: hysteresis (keep holdings until they fall below this rank)
    weighting: str = "equal"        # equal | invvol | tilt (all eligible names, w ~ max(0, 1 + tilt*z))
    tilt: float = 1.0               # tilt strength for weighting="tilt"
    event: bool = False             # check weekly, rebalance on events (rank decay, regime change) or `every`
    event_decay: int = 4            # holdings below k_exit that trigger an event rebalance
    vol_target: float = 0.0         # >0: scale stock book to this annual vol (rest in SHY), cap 1.0
    window: int = 756
    min_t: float = 0.0


def _weights_for(spec: Spec, book: ICBook | None, ridge: RidgeStacker | None, P, date) -> pd.Series:
    if spec.stacker.startswith("single:"):
        s = spec.stacker.split(":", 1)[1]
        return pd.Series({s: 1.0})
    if spec.stacker.startswith("equal:"):
        return pd.Series({s: 1.0 for s in spec.stacker.split(":", 1)[1].split(",")})
    if spec.stacker == "ic":
        return book.weights_ic(date, spec.window, spec.min_t)
    if spec.stacker == "hedge":
        return book.weights_hedge(date)
    if spec.stacker == "ic_regime":
        return book.weights_regime(date, P.regime.loc[date])
    if spec.stacker == "ridge":
        return ridge.weights(date)
    raise ValueError(spec.stacker)


def learners(spec: Spec, P: ResearchPanel, signals: list[str], books: dict, ridges: dict):
    """The IC book / ridge stacker a spec needs (shared across specs through the caches)."""
    book = books.get(spec.H)
    if book is None and spec.stacker in ("ic", "ic_regime", "hedge"):
        book = books[spec.H] = ICBook(P, spec.H, signals)
    ridge = None
    if spec.stacker == "ridge":
        key = (spec.H, spec.window)
        ridge = ridges.get(key) or ridges.setdefault(key, RidgeStacker(P, spec.H, signals, spec.window))
    return book, ridge


def targets_at(spec: Spec, P: ResearchPanel, d, score: pd.Series, held: list[str],
               daily_ret: pd.DataFrame) -> tuple[dict, list[str]]:
    """Portfolio weights (incl. SHY) on decision date d from a composite score; returns (targets, holdings)."""
    rk = score.rank(ascending=False, method="first")
    if spec.weighting == "tilt":
        z = (score - score.mean()) / score.std()
        raw = (1 + spec.tilt * z).clip(lower=0)
        w = raw / raw.sum()
        w = w[w > 0]
        held = list(w.index)
    else:
        if spec.k_exit > spec.k and held:
            keep = [t for t in held if rk.get(t, 1e9) <= spec.k_exit]
            new = [t for t in rk.sort_values().index if t not in keep][: max(0, spec.k - len(keep))]
            held = keep + new
        else:
            held = list(rk.sort_values().index[: spec.k])
        if spec.weighting == "invvol":
            iv = 1 / P.vol20.loc[d, held].clip(lower=0.005)
            w = iv / iv.sum()
        else:
            w = pd.Series(1.0 / len(held), index=held)
    gross = 1.0
    if spec.vol_target > 0:
        p = P.dates.get_loc(d)
        hist = daily_ret.iloc[max(0, p - 60):p + 1].reindex(columns=held).fillna(0.0)
        rv = float((hist @ w.values).std() * np.sqrt(252))
        gross = min(1.0, spec.vol_target / rv) if rv > 0 else 1.0
    tgt = (w * gross).to_dict()
    if gross < 1.0:
        tgt["SHY"] = 1.0 - gross
    return tgt, held


def run_spec(spec: Spec, P: ResearchPanel, signals: list[str], start: str, books: dict, ridges: dict,
             daily_ret: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (targets by decision date incl. SHY, signal weights by decision date)."""
    book, ridge = learners(spec, P, signals, books, ridges)
    dates = P.dates[P.dates >= start]
    check_every = 5 if spec.event else spec.every
    held: list[str] = []
    last_reb, last_state = -10**9, None
    rows, wrows = {}, {}
    for i in range(0, len(dates), check_every):
        d = dates[i]
        sw = _weights_for(spec, book, ridge, P, d)
        score = composite(P, d, sw)
        if score.empty:
            continue
        state = P.regime.loc[d]
        due = i - last_reb >= spec.every
        if spec.event and held and not due:
            rk = score.rank(ascending=False, method="first")
            k_exit = spec.k_exit or spec.k * 2
            decayed = 0 if spec.weighting == "tilt" else sum(1 for t in held if rk.get(t, 1e9) > k_exit)
            if not (decayed >= spec.event_decay or state != last_state):
                continue
        rows[d], held = targets_at(spec, P, d, score, held, daily_ret)
        wrows[d] = sw
        last_reb, last_state = i, state
    T = pd.DataFrame.from_dict(rows, orient="index").fillna(0.0)
    if "SHY" not in T:
        T["SHY"] = 0.0
    W = pd.DataFrame.from_dict(wrows, orient="index").fillna(0.0)
    return T, W
