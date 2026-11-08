"""Instrumented PCA (Kelly, Pruitt & Su 2019) for residual-return targets (v4 plan sec. 5).

r_{i,t} = c_{i,t}' Gamma f_t + eps_{i,t}. Gamma (L x K) is fit by alternating least squares
on the TRAINING window only; residuals eps are the stock-specific part of returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CHARS = ["beta", "vol20", "dollar_vol", "mom12_1", "ret21", "group_mom63"]


def _design(X: pd.DataFrame) -> pd.DataFrame:
    C = X[CHARS].astype(float).fillna(0.0).copy()
    C["const"] = 1.0
    return C


class IPCA:
    def __init__(self, K: int = 3, iters: int = 30, ridge: float = 1e-3):
        self.K, self.iters, self.ridge = K, iters, ridge
        self.gamma: np.ndarray | None = None

    def _factors(self, C, r, G):
        B = C @ G
        return np.linalg.solve(B.T @ B + self.ridge * np.eye(self.K), B.T @ r)

    def fit(self, X: pd.DataFrame, r: pd.Series) -> "IPCA":
        C = _design(X)
        df = C.join(r.rename("_r"), how="inner").dropna()
        groups = [(g[C.columns].values, g["_r"].values) for _, g in df.groupby(level=0) if len(g) >= 10]
        L = len(C.columns)
        # init with PCA of characteristic-managed portfolios
        Q = np.array([c.T @ y / len(y) for c, y in groups])
        _, _, Vt = np.linalg.svd(Q - Q.mean(0), full_matrices=False)
        G = Vt[: self.K].T.copy()
        for _ in range(self.iters):
            F = [self._factors(c, y, G) for c, y in groups]
            A = np.zeros((L * self.K, L * self.K))
            b = np.zeros(L * self.K)
            for (c, y), f in zip(groups, F):
                Z = np.kron(c, f[None, :])          # n x (L*K)
                A += Z.T @ Z
                b += Z.T @ y
            G_new = np.linalg.solve(A + self.ridge * np.eye(len(b)), b).reshape(L, self.K)
            q, _ = np.linalg.qr(G_new)               # identification: orthonormal columns
            if np.abs(q - G).max() < 1e-6:
                G = q
                break
            G = q
        self.gamma = G
        return self

    def residuals(self, X: pd.DataFrame, r: pd.Series) -> pd.Series:
        """Cross-sectional residual per date given that date's realised returns."""
        C = _design(X)
        df = C.join(r.rename("_r"), how="inner").dropna()
        out = []
        for d, g in df.groupby(level=0):
            c, y = g[C.columns].values, g["_r"].values
            if len(y) < 10:
                continue
            f = self._factors(c, y, self.gamma)
            out.append(pd.Series(y - c @ self.gamma @ f, index=g.index))
        return pd.concat(out) if out else pd.Series(dtype=float)

    def to_dict(self):
        return {"K": self.K, "gamma": self.gamma.tolist()}

    @classmethod
    def from_dict(cls, d):
        m = cls(K=d["K"])
        m.gamma = np.array(d["gamma"])
        return m
