"""Online learners for cross-asset forecasting from macro state, and the meta-stacker that weights them.

Everything runs on a grid of decision dates every STEP trading days. A learner's forecast at grid row i uses
labels of rows j <= i - gap only, where gap = ceil((H+1)/STEP): the H-day forward return of row j (open j+1 ->
open j+1+H) is fully realised before the close of row i. Unsupervised steps (PCA, clustering) may use the
features of every row up to i, because features are known when they are dated.

Each learner returns a (rows x assets) array of *conditional* expected excess returns over H days: the
deviation of the asset's return from its own historical mean given today's state. The risk-parity base
portfolio already assumes equal Sharpe ratios; the stack only tilts away from it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .catalog import CASH
from .data import MacroData

STEP = 5
MIN_ROWS = 156          # 3 years of matured weekly labels before a learner may speak for an asset


@dataclass
class Grid:
    dates: pd.DatetimeIndex
    assets: list
    Z: np.ndarray            # macro z-features (rows x F), NaN -> 0
    feats: list
    AF: np.ndarray           # own-asset features (rows x assets x k), time-series z, NaN -> 0
    af_names: list
    Y: np.ndarray            # label: H-day forward excess return (rows x assets)
    vol: np.ndarray          # annualised 60d vol (rows x assets)
    elig: np.ndarray         # tradable with >= 2 years of history
    H: int

    @property
    def gap(self) -> int:
        return math.ceil((self.H + 1) / STEP)

    @property
    def volH(self) -> np.ndarray:
        return self.vol * math.sqrt(self.H / 252)


def _zexp_frame(df: pd.DataFrame, min_periods: int = 252) -> pd.DataFrame:
    m = df.expanding(min_periods).mean()
    s = df.expanding(min_periods).std()
    return ((df - m) / s.replace(0, np.nan)).clip(-4, 4)


def make_grid(md: MacroData, Z: pd.DataFrame, asig: dict, H: int, start: str = "2003-01-01",
              features: list | None = None, anchor: str = "start") -> Grid:
    """Decision rows every STEP trading days from `start`. anchor="end" shifts the rows so the last one is the
    latest trading day (used by the forward record to score today)."""
    risky = [a for a in md.assets if a != CASH]
    pos = np.arange(len(md.dates))
    first = md.dates.get_indexer([md.dates[md.dates >= start][0]])[0]
    if anchor == "end":
        first += (len(md.dates) - 1 - first) % STEP
    rows = md.dates[pos[first::STEP]]
    feats = list(features) if features is not None else list(Z.columns)
    Zg = Z.reindex(rows)[feats].fillna(0.0).to_numpy(float)
    af_names = ["mom12_1", "mom3", "trend200", "rev5"]
    AF = np.stack([_zexp_frame(asig[n][risky]).reindex(rows).fillna(0.0).to_numpy(float) for n in af_names], axis=2)
    Y = md.fwd(H)[risky].reindex(rows).to_numpy(float)
    vol = asig["vol60"][risky].reindex(rows).to_numpy(float)
    hist = md.close[risky].notna().cumsum().reindex(rows).to_numpy(float)
    elig = (hist >= 504) & np.isfinite(vol) & md.asset_open[risky].reindex(rows).notna().to_numpy()
    return Grid(rows, risky, Zg, feats, AF, af_names, Y, vol, elig, H)


# --------------------------------------------------------------------------------------------- learners
def _window(i: int, g: Grid, window: int | None) -> slice:
    hi = i - g.gap + 1
    lo = 0 if window is None else max(0, hi - window)
    return slice(lo, max(lo, hi))


def ridge(g: Grid, lam: float = 1.0, window: int | None = 520, refit: int = 4, use_pca: int = 0) -> np.ndarray:
    """Per-asset ridge on [macro z (or its first `use_pca` principal components), own-asset features]."""
    n, A = g.Y.shape
    out = np.full((n, A), np.nan)
    P = pca_scores(g, use_pca) if use_pca else None
    beta = {}
    for i in range(n):
        if i % refit == 0:
            sl = _window(i, g, window)
            for a in range(A):
                Xa = _design(g, P, sl, a)
                y = g.Y[sl, a]
                ok = np.isfinite(y)
                if ok.sum() < MIN_ROWS:
                    beta.pop(a, None)
                    continue
                X, yy = Xa[ok], y[ok]
                xm, ym = X.mean(0), yy.mean()
                Xc = X - xm
                k = Xc.shape[1]
                b = np.linalg.solve(Xc.T @ Xc + lam * len(yy) * np.eye(k), Xc.T @ (yy - ym))
                beta[a] = (xm, b)
        for a, (xm, b) in beta.items():
            out[i, a] = (_design(g, P, slice(i, i + 1), a)[0] - xm) @ b
    return out


def _design(g: Grid, P, sl: slice, a: int) -> np.ndarray:
    base = g.Z[sl] if P is None else P[sl]
    return np.concatenate([base, g.AF[sl, a, :]], axis=1)


def pca_scores(g: Grid, k: int = 8, refit: int = 12) -> np.ndarray:
    """Causal principal components of the macro state (loadings refit every `refit` rows on rows <= i)."""
    n = len(g.dates)
    k = min(k, g.Z.shape[1])                     # a single signal group may have fewer signals than k
    out = np.zeros((n, k))
    V = None
    for i in range(n):
        if V is None or i % refit == 0:
            Zp = g.Z[: i + 1]
            if len(Zp) > k * 4:
                _, _, vt = np.linalg.svd(Zp - Zp.mean(0), full_matrices=False)
                V = vt[:k].T
        if V is not None:
            out[i] = g.Z[i] @ V
    return out


def _loadings(g: Grid, i: int, k: int) -> np.ndarray | None:
    k = min(k, g.Z.shape[1])
    Zp = g.Z[: i + 1]
    if len(Zp) <= k * 4:
        return None
    _, _, vt = np.linalg.svd(Zp - Zp.mean(0), full_matrices=False)
    return vt[:k].T


def knn(g: Grid, K: int = 40, k: int = 8, window: int | None = None, refit: int = 12) -> np.ndarray:
    """Historical analogues: average forward return after the K most similar macro states (PCA space)."""
    n, A = g.Y.shape
    out = np.full((n, A), np.nan)
    V = None
    for i in range(n):
        if V is None or i % refit == 0:
            V = _loadings(g, i, k)
        sl = _window(i, g, window)
        if V is None or sl.stop - sl.start < MIN_ROWS:
            continue
        S = g.Z[sl] @ V
        d = ((S - g.Z[i] @ V) ** 2).sum(1)
        nb = np.argsort(d)[:K]
        Yw = g.Y[sl]
        cnt = np.isfinite(Yw).sum(0)
        out[i] = np.where(cnt >= MIN_ROWS, np.nanmean(Yw[nb], 0) - np.nanmean(Yw, 0), np.nan)
    return out


def cluster(g: Grid, n_clusters: int = 6, k: int = 8, refit: int = 52, shrink: float = 50.0,
            window: int | None = None, return_labels: bool = False):
    """Macro regimes by k-means on the PCA state; forecast = shrunk regime mean - overall mean."""
    from sklearn.cluster import KMeans
    n, A = g.Y.shape
    out = np.full((n, A), np.nan)
    labels = np.full(n, -1)
    km, V = None, None
    for i in range(n):
        if km is None or i % refit == 0:
            V = _loadings(g, i, k)
            if V is not None and i + 1 >= MIN_ROWS:
                km = KMeans(n_clusters, n_init=4, random_state=0).fit(g.Z[: i + 1] @ V)
        if km is None:
            continue
        labels[i] = km.predict((g.Z[i] @ V)[None])[0]
        sl = _window(i, g, window)
        if sl.stop - sl.start < MIN_ROWS:
            continue
        lab = km.predict(g.Z[sl] @ V)
        Yw = g.Y[sl]
        m_all = np.nanmean(Yw, 0)
        sel = Yw[lab == labels[i]]
        nc = np.isfinite(sel).sum(0)
        mc = np.where(nc > 0, np.nansum(sel, 0) / np.maximum(nc, 1), 0.0)
        dev = nc / (nc + shrink) * (mc - m_all)
        out[i] = np.where(np.isfinite(Yw).sum(0) >= MIN_ROWS, dev, np.nan)
    return (out, labels) if return_labels else out


def tsic(g: Grid, top: int = 10, window: int | None = 520, refit: int = 4, k0: float = 20.0) -> np.ndarray:
    """Per asset: the `top` features by shrunk time-series IC, combined with IC weights."""
    n, A = g.Y.shape
    out = np.full((n, A), np.nan)
    model = {}
    for i in range(n):
        if i % refit == 0:
            sl = _window(i, g, window)
            for a in range(A):
                X = _design(g, None, sl, a)
                y = g.Y[sl, a]
                ok = np.isfinite(y)
                if ok.sum() < MIN_ROWS:
                    model.pop(a, None)
                    continue
                X, yy = X[ok], y[ok]
                Xc, yc = X - X.mean(0), yy - yy.mean()
                den = np.sqrt((Xc ** 2).sum(0) * (yc ** 2).sum())
                ic = np.where(den > 0, Xc.T @ yc / np.where(den > 0, den, 1), 0.0)
                n_eff = len(yy) * STEP / g.H
                ic = ic * n_eff / (n_eff + k0)
                idx = np.argsort(-np.abs(ic))[:top]
                w = ic[idx]
                model[a] = (idx, w, X.mean(0)[idx], X.std(0)[idx] + 1e-9, yy.std(), np.abs(w).mean())
        for a, (idx, w, xm, xs, sy, mic) in model.items():
            x = (_design(g, None, slice(i, i + 1), a)[0, idx] - xm) / xs
            comp = (w * x).sum() / (np.abs(w).sum() + 1e-12)
            out[i, a] = sy * mic * comp * math.sqrt(top) / 2
    return out


# Economic priors: fixed signs, no fitting. Each class: list of (feature, sign).
CLASS = {
    "equity": ["SPY", "QQQ", "IWM", "XLK", "XLF", "XLE", "XLV", "XLU", "XLP", "XLI", "XLB", "XLY", "VNQ",
               "EFA", "EEM", "EWJ", "EWY", "FXI", "EWG"],
    "bonds": ["TLT", "IEF", "TIP"], "credit": ["LQD", "HYG", "EMB"], "gold": ["GLD", "SLV"],
    "commodity": ["DBC", "USO"], "usd": ["UUP"], "yen": ["FXY"],
}
PRIORS = {
    "equity": [("net_liq_chg13w", 1), ("nfci_chg13w", -1), ("baa_spread_chg60", -1), ("hy_vs_ief_mom60", 1),
               ("copper_gold_chg60", 1), ("oecd_cli_chg3m", 1), ("claims_chg13w", -1), ("global_breadth", 1),
               ("vix_term", -1), ("vrp", 1), ("audjpy_mom20", 1), ("buffett", -1)],
    "bonds": [("core_cpi_accel", -1), ("breakeven10_chg60", -1), ("claims_chg13w", 1), ("cfnai_ma3", -1),
              ("oecd_cli_chg3m", -1), ("vix_chg20", 1), ("copper_gold_chg60", -1)],
    "credit": [("baa_spread_chg60", -1), ("nfci_chg13w", -1), ("net_liq_chg13w", 1), ("hy_vs_ief_mom60", 1),
               ("vix_term", -1)],
    "gold": [("real10_chg60", -1), ("dxy_mom60", -1), ("breakeven10_chg60", 1), ("net_liq_chg52w", 1)],
    "commodity": [("copper_gold_chg60", 1), ("exports_asia_yoy", 1), ("dxy_mom60", -1), ("breakeven10_chg60", 1)],
    "usd": [("dxy_mom60", 1), ("carry_usde_3m", 1), ("copper_gold_chg60", -1), ("vix_chg20", 1)],
    "yen": [("carry_usjp_chg120", -1), ("audjpy_mom20", -1), ("usdjpy_rv20", 1), ("usdjpy_mom60", -1)],
}
EM_EXTRA = {"EEM": [("dxy_mom60", -1), ("exports_asia_yoy", 1)], "EWY": [("dxy_mom60", -1), ("exports_asia_yoy", 1)],
            "FXI": [("dxy_mom60", -1), ("usdcny_mom60", -1)]}


def asset_class(a: str) -> str:
    return next((c for c, xs in CLASS.items() if a in xs), "equity")


def prior(g: Grid, ic: float = 0.1) -> np.ndarray:
    """Hand-written macro priors (signs from economics, not from data), scaled as an IC of `ic`."""
    n, A = g.Y.shape
    col = {f: j for j, f in enumerate(g.feats)}
    out = np.zeros((n, A))
    for a, name in enumerate(g.assets):
        rules = PRIORS[asset_class(name)] + EM_EXTRA.get(name, [])
        rules = [(f, s) for f, s in rules if f in col]
        if rules:
            out[:, a] = np.mean([s * g.Z[:, col[f]] for f, s in rules], axis=0)
    return out * ic * g.volH


def trend(g: Grid, ic: float = 0.1) -> np.ndarray:
    """Time-series momentum of each asset (12-1 momentum and distance from the 200d average)."""
    j = {n: k for k, n in enumerate(g.af_names)}
    return (g.AF[:, :, j["mom12_1"]] + g.AF[:, :, j["trend200"]]) / 2 * ic * g.volH


def learner_suite(g: Grid, params: dict | None = None) -> dict[str, np.ndarray]:
    p = params or {}
    out = {
        "trend": trend(g),
        "prior": prior(g),
        "ridge": ridge(g, lam=p.get("ridge_lam", 1.0), window=p.get("window", 520)),
        "pca_ridge": ridge(g, lam=p.get("pca_lam", 0.1), window=p.get("window", 520), use_pca=p.get("pca_k", 8)),
        "knn": knn(g, K=p.get("knn_k", 40), k=p.get("pca_k", 8)),
        "tsic": tsic(g, top=p.get("tsic_top", 10), window=p.get("window", 520)),
    }
    out["cluster"], _ = cluster(g, n_clusters=p.get("n_clusters", 6), k=p.get("pca_k", 8), return_labels=True)
    return out


# --------------------------------------------------------------------------------------------- meta-stacker
def csz(x: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Cross-sectional rank z-score over eligible assets (0 elsewhere / when undefined)."""
    out = np.zeros_like(x, dtype=float)
    for i in range(x.shape[0]):
        m = mask[i] & np.isfinite(x[i])
        if m.sum() < 3:
            continue
        r = pd.Series(x[i, m]).rank().to_numpy()
        r = (r - r.mean()) / (r.std() + 1e-12)
        out[i, m] = r
    return out


def realised_ic(g: Grid, fc: np.ndarray) -> np.ndarray:
    """Per row: cross-sectional Spearman IC between the forecast (Sharpe units) and the realised label."""
    s = fc / g.volH
    y = g.Y / g.volH
    out = np.full(len(g.dates), np.nan)
    for i in range(len(g.dates)):
        m = g.elig[i] & np.isfinite(s[i]) & np.isfinite(y[i])
        if m.sum() >= 8:
            out[i] = pd.Series(s[i, m]).corr(pd.Series(y[i, m]), method="spearman")
    return out


def meta(g: Grid, fcs: dict, window: int = 156, min_rows: int = 26, mode: str = "icir",
         regime: np.ndarray | None = None, k0: float = 26.0):
    """Combine learners with weights = max(0, ICIR of their matured past cross-sectional ICs).

    mode 'equal': equal weights. With `regime` (labels per row), the ICIR is computed over past rows in the
    current regime, shrunk to the unconditional ICIR with k0 pseudo-rows.
    Returns (combined score rows x assets in cross-sectional z units, weights DataFrame)."""
    names = list(fcs)
    Zs = {k: csz(fcs[k] / g.volH, g.elig) for k in names}
    ics = np.column_stack([realised_ic(g, fcs[k]) for k in names])
    n = len(g.dates)
    W = np.zeros((n, len(names)))
    for i in range(n):
        if mode == "equal":
            W[i] = 1.0
        else:
            sl = _window(i, g, window)
            past = ics[sl]
            if np.isfinite(past).all(1).sum() < min_rows:
                continue
            m, s = np.nanmean(past, 0), np.nanstd(past, 0) + 1e-6
            ir = m / s
            if regime is not None and regime[i] >= 0:
                lab = regime[sl]
                pr = past[lab == regime[i]]
                nr = np.isfinite(pr).all(1).sum()
                if nr >= 3:
                    irr = np.nanmean(pr, 0) / (np.nanstd(pr, 0) + 1e-6)
                    ir = (nr * irr + k0 * ir) / (nr + k0)
            W[i] = np.maximum(ir, 0.0)
        if W[i].sum() > 0:
            W[i] /= W[i].sum()
    comb = sum(W[:, [j]] * Zs[k] for j, k in enumerate(names))
    return comb, pd.DataFrame(W, index=g.dates, columns=names), pd.DataFrame(ics, index=g.dates, columns=names)
