"""10-decile distributional model (LightGBM multiclass baseline).

Consistent formulation (see docs/PLAN_REVIEW.md 2.4): the classifier gives
p_k = P(stock lands in cross-sectional decile k); each bin has a learned
representative value zbar_k (mean vol-scaled excess return in that bin) and
edges e_0..e_10. Return-space values: q_{i,k} = sigma_{i,h} * zbar_k.
"""
from __future__ import annotations

from pathlib import Path

import json
import os
import lightgbm as lgb
import numpy as np
import pandas as pd

from ..config import CFG


class DecileModel:
    def __init__(self, params: dict | None = None):
        self.params = dict(params or CFG.lgbm_params)
        self.booster: lgb.Booster | None = None
        self.features: list[str] = []
        self.zbar = np.zeros(CFG.n_deciles)
        self.edges = np.zeros(CFG.n_deciles + 1)
        self.train_end: str | None = None

    def fit(self, X: pd.DataFrame, y: pd.DataFrame) -> "DecileModel":
        d = X.join(y[["decile", "z"]], how="inner").dropna(subset=["decile", "z"])
        self.features = list(X.columns)
        p = dict(self.params)
        rounds = p.pop("num_boost_round", 300)
        if os.environ.get("QTS_DETERMINISTIC"):   # bit-reproducible across machines (tests); slower
            p.update(deterministic=True, force_row_wise=True, num_threads=1)
        ds = lgb.Dataset(d[self.features], label=d["decile"].astype(int))
        self.booster = lgb.train(p, ds, num_boost_round=rounds)
        zc = d["z"].clip(-6, 6)
        self.zbar = d.groupby("decile")["z"].apply(lambda s: s.clip(-6, 6).mean()).reindex(range(10)).values
        qs = np.quantile(zc, np.linspace(0, 1, CFG.n_deciles + 1))
        qs[0], qs[-1] = np.quantile(zc, 0.005), np.quantile(zc, 0.995)
        self.edges = qs
        self.train_end = str(d.index.get_level_values(0).max().date())
        return self

    def predict_proba(self, X: pd.DataFrame) -> pd.DataFrame:
        pr = self.booster.predict(X[self.features])
        return pd.DataFrame(pr, index=X.index, columns=[f"p{k+1}" for k in range(CFG.n_deciles)])

    # ---- persistence ----
    def save(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        self.booster.save_model(str(path / "booster.txt"))
        (path / "meta.json").write_text(json.dumps(dict(
            features=self.features, zbar=list(map(float, self.zbar)),
            edges=list(map(float, self.edges)), train_end=self.train_end), indent=1))

    @classmethod
    def load(cls, path: Path) -> "DecileModel":
        m = cls()
        m.booster = lgb.Booster(model_file=str(path / "booster.txt"))
        meta = json.loads((path / "meta.json").read_text())
        m.features, m.train_end = meta["features"], meta["train_end"]
        m.zbar, m.edges = np.array(meta["zbar"]), np.array(meta["edges"])
        return m


def predictive_quantile(p: np.ndarray, edges: np.ndarray, tau: float) -> np.ndarray:
    """Quantile of the piecewise-uniform predictive distribution (rows of p)."""
    cdf = np.cumsum(p, axis=1)
    k = (cdf < tau).sum(axis=1).clip(max=p.shape[1] - 1)
    prev = np.where(k > 0, cdf[np.arange(len(p)), k - 1], 0.0)
    pk = p[np.arange(len(p)), k]
    frac = np.clip((tau - prev) / np.maximum(pk, 1e-12), 0, 1)
    return edges[k] + frac * (edges[k + 1] - edges[k])
