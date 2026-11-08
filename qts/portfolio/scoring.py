"""Decile distribution -> expected return, true CVaR_0.2, convexity G, boosted alpha, caps."""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import CFG, RegimeBand


def softplus(x):
    return np.log1p(np.exp(-np.abs(x))) + np.maximum(x, 0)


def cvar_discrete(q: np.ndarray, p: np.ndarray, level: float = 0.2) -> np.ndarray:
    """Expected shortfall of the worst `level` mass of a discrete distribution.
    q must be ascending along axis 1 (it is: zbar is monotone)."""
    cum = np.cumsum(p, axis=1)
    prev = np.hstack([np.zeros((len(p), 1)), cum[:, :-1]])
    take = np.clip(np.minimum(cum, level) - prev, 0, None)
    return -(take * q).sum(axis=1) / level


def score(P: pd.DataFrame, zbar: np.ndarray, sigma_h: pd.Series, align: pd.Series,
          band: RegimeBand, shift_flag: bool, s13f: pd.Series | None = None) -> pd.DataFrame:
    p = P.values
    sig = sigma_h.reindex(P.index).values
    q = sig[:, None] * zbar[None, :]                      # return-space decile values (excess)
    mu = (p * q).sum(axis=1)
    cvar = cvar_discrete(q, p)
    up = (p[:, 7:] * np.maximum(q[:, 7:], 0)).sum(1)
    dn = (p[:, :3] * np.abs(np.minimum(q[:, :3], 0))).sum(1)
    A = align.reindex(P.index).fillna(0).values
    G = np.clip(up / (dn + 1e-4) * np.exp(CFG.kappa_align * A), 0, 10)
    S = 0.0 if s13f is None else s13f.reindex(P.index).fillna(0).values
    psi = softplus(G - CFG.tau_G) * (1 + 0.0 * S) * (0.0 if shift_flag else 1.0)  # gamma_13F = 0 until 13F is validated
    alpha = mu + band.beta_growth * CFG.psi_scale * sig * psi
    top = p[:, 8] + p[:, 9]
    cap = CFG.w_max_base * (1 + band.theta_boost * (top > CFG.p_top_threshold) * G / 10.0)
    cap = np.minimum(cap, CFG.w_max_boosted)
    return pd.DataFrame(dict(mu=mu, cvar=cvar, G=G, psi=psi, alpha=alpha, cap=cap, p_top=top,
                             sigma_h=sig), index=P.index)


def drag_leveraged(L: float, sigma_daily: float, h: int) -> float:
    """Volatility drag of a daily-rebalanced L-x ETF over h days (plan sec. 6)."""
    return 0.5 * L * (L - 1) * sigma_daily ** 2 * h
