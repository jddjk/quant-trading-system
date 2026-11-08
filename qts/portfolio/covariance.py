"""Covariance estimators (pluggable): Ledoit-Wolf (v1) and Gerber + Marchenko-Pastur RMT (v4 plan sec. 4)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf


def ledoit_wolf(returns: pd.DataFrame, horizon: int) -> np.ndarray:
    R = returns.fillna(0.0).values
    return LedoitWolf().fit(R).covariance_ * horizon


def gerber_rmt(returns: pd.DataFrame, horizon: int, c: float = 0.5) -> np.ndarray:
    """Gerber co-movement correlation, eigenvalues inside the Marchenko-Pastur noise band
    replaced by their average, rescaled to a correlation matrix and multiplied by vols."""
    R = returns.fillna(0.0).values
    T, N = R.shape
    sd = R.std(axis=0) + 1e-12
    M = np.where(R >= c * sd, 1.0, np.where(R <= -c * sd, -1.0, 0.0))
    num = M.T @ M                               # concordant - discordant counts
    nz = (M != 0).astype(float)
    den = T - (1 - nz).T @ (1 - nz)             # pairs where not both inside the threshold
    G = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
    np.fill_diagonal(G, 1.0)
    lam, V = np.linalg.eigh(G)
    lam_plus = (1 + np.sqrt(N / max(T, 1))) ** 2
    noise = lam <= lam_plus
    if noise.any():
        lam = lam.copy()
        lam[noise] = lam[noise].mean()
    lam = np.clip(lam, 1e-6, None)
    C = (V * lam) @ V.T
    d = np.sqrt(np.diag(C))
    C = C / np.outer(d, d)
    return C * np.outer(sd, sd) * horizon


COVARIANCE = {"ledoit_wolf": ledoit_wolf, "gerber_rmt": gerber_rmt}
