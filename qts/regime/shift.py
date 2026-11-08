"""Distribution-shift scores: Mahalanobis distance + sliced Wasserstein-1."""
from __future__ import annotations

import numpy as np
import pandas as pd


def mahalanobis_shift(F: pd.DataFrame, ref: int = 504, gap: int = 21) -> pd.Series:
    """Squared Mahalanobis distance of today's state vs a trailing reference window
    that ends `gap` days ago (so the recent episode doesn't contaminate the reference)."""
    X = F.values
    out = np.full(len(F), np.nan)
    for t in range(ref + gap, len(F)):
        R = X[t - gap - ref:t - gap]
        R = R[np.isfinite(R).all(axis=1)]
        if len(R) < ref // 2 or not np.isfinite(X[t]).all():
            continue
        mu = R.mean(0)
        S = np.cov(R.T) + 1e-6 * np.eye(R.shape[1])
        d = X[t] - mu
        out[t] = float(d @ np.linalg.solve(S, d))
    return pd.Series(out, index=F.index)


def sliced_w1(F: pd.DataFrame, recent: int = 21, ref: int = 504, n_proj: int = 16, seed: int = 0) -> pd.Series:
    """Sliced Wasserstein-1 between the last `recent` days and the reference window
    (features standardised by the reference). Computed weekly, forward-filled."""
    rng = np.random.default_rng(seed)
    P = rng.normal(size=(F.shape[1], n_proj))
    P /= np.linalg.norm(P, axis=0)
    X = F.values
    out = np.full(len(F), np.nan)
    qs = np.linspace(0.05, 0.95, 19)
    for t in range(ref + recent, len(F), 5):
        A = X[t - recent + 1:t + 1]
        B = X[t - recent - ref + 1:t - recent + 1]
        A, B = A[np.isfinite(A).all(1)], B[np.isfinite(B).all(1)]
        if len(A) < 10 or len(B) < 100:
            continue
        m, s = B.mean(0), B.std(0) + 1e-9
        a, b = ((A - m) / s) @ P, ((B - m) / s) @ P
        out[t] = float(np.mean(np.abs(np.quantile(a, qs, axis=0) - np.quantile(b, qs, axis=0))))
    return pd.Series(out, index=F.index).ffill()
