"""Vectorised, strictly causal technical indicators on wide (date x ticker) frames.

Every function uses only information up to and including row t.
Recursive (EWM) definitions are the batch equivalent of the O(1) incremental
ring-buffer updates in the plan; `IncrementalEMA` shows the streaming form.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def ema(x: pd.DataFrame, span: int) -> pd.DataFrame:
    return x.ewm(span=span, adjust=False, min_periods=span).mean()


def wilder(x: pd.DataFrame, n: int) -> pd.DataFrame:
    return x.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()


def true_range(h, l, c):
    pc = c.shift(1)
    return np.maximum(h - l, np.maximum((h - pc).abs(), (l - pc).abs()))


def atr(h, l, c, n=14):
    return wilder(true_range(h, l, c), n)


def rsi(c, n=14):
    d = c.diff()
    up, dn = wilder(d.clip(lower=0), n), wilder((-d).clip(lower=0), n)
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def macd_hist(c, fast=12, slow=26, sig=9):
    m = ema(c, fast) - ema(c, slow)
    return m - ema(m, sig)


def adx(h, l, c, n=14):
    up, dn = h.diff(), -l.diff()
    pdm = up.where((up > dn) & (up > 0), 0.0)
    ndm = dn.where((dn > up) & (dn > 0), 0.0)
    tr = wilder(true_range(h, l, c), n)
    pdi = 100 * wilder(pdm, n) / tr
    ndi = 100 * wilder(ndm, n) / tr
    dx = 100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)
    return wilder(dx, n), pdi - ndi


def bollinger(c, n=20, k=2.0):
    mid = c.rolling(n).mean()
    sd = c.rolling(n).std()
    return mid - k * sd, mid, mid + k * sd


def keltner(h, l, c, n=20, m=1.5):
    mid = ema(c, n)
    a = atr(h, l, c, n)
    return mid - m * a, mid + m * a


def mfi(h, l, c, v, n=14):
    tp = (h + l + c) / 3
    mf = tp * v
    pos = mf.where(tp > tp.shift(1), 0.0).rolling(n).sum()
    neg = mf.where(tp < tp.shift(1), 0.0).rolling(n).sum()
    return 100 - 100 / (1 + pos / neg.replace(0, np.nan))


def cmf(h, l, c, v, n=20):
    rng = (h - l).replace(0, np.nan)
    mfm = ((c - l) - (h - c)) / rng
    return (mfm * v).rolling(n).sum() / v.rolling(n).sum()


def obv(c, v):
    return (np.sign(c.diff()).fillna(0) * v).cumsum()


def variance_ratio(logret: pd.DataFrame, q=10, n=120):
    """Lo-MacKinlay variance ratio: VR>1 <=> persistence (Hurst H>0.5 analogue)."""
    v1 = logret.rolling(n).var()
    vq = logret.rolling(q).sum().rolling(n).var()
    return vq / (q * v1)


def rolling_beta(r: pd.DataFrame, m: pd.Series, n=126):
    cov = r.rolling(n).cov(m)
    return cov.div(m.rolling(n).var(), axis=0)


class IncrementalEMA:
    """O(1) streaming EMA state (used by live monitors; batch code uses ewm)."""

    def __init__(self, span: int):
        self.a = 2.0 / (span + 1)
        self.v: float | None = None

    def update(self, x: float) -> float:
        self.v = x if self.v is None else self.a * x + (1 - self.a) * self.v
        return self.v
