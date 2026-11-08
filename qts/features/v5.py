"""Daily-frequency adaptations of plan-v5 signals (all strictly causal).

* Residual reversal (Avellaneda & Lee 2010 style): -sum of standardized market residuals over n days.
* Lead-lag spread (plan v5 strategy 3, daily): leaders' standardized residual impulse minus the
  follower's own, with a magnetic-Laplacian style directed weight sin(2*pi*q*Theta) on a lag-1
  lead-lag matrix re-estimated weekly from the trailing 126 days.
* Price-flow Levy area (plan v5 strategy 1, daily): signed area between the normalised price path and
  the normalised signed-volume path over 20 days (2nd-order path signature, antisymmetric part).
  > 0 means flow led price.
Returned as cross-sectional ranks in [-1, 1], aligned to the (date, ticker) index of ctx.X.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..data.store import MarketData


def residuals(md: MarketData) -> tuple[pd.DataFrame, pd.DataFrame]:
    r = md.stocks.close.pct_change(fill_method=None)
    spy = md.context.close["SPY"].pct_change()
    beta = r.rolling(126, min_periods=60).cov(spy).div(spy.rolling(126, min_periods=60).var(), axis=0)
    eps = r - beta.mul(spy, axis=0)
    return eps, eps / eps.rolling(60, min_periods=40).std()


def lead_lag_spread(eps_s: pd.DataFrame, window: int = 126, step: int = 5, q: float = 0.25,
                    tau_phase: float = 0.15, tau_sim: float = 0.25) -> pd.DataFrame:
    E = eps_s.fillna(0.0)
    vals = E.values
    out = np.full(vals.shape, np.nan)
    for t in range(window + 1, len(E), step):
        X = vals[t - window:t]                        # strictly before t
        Xl, Xc = X[:-1], X[1:]
        Xl = (Xl - Xl.mean(0)) / (Xl.std(0) + 1e-9)
        Xc = (Xc - Xc.mean(0)) / (Xc.std(0) + 1e-9)
        L = Xl.T @ Xc / len(Xl)                       # L[i, j] = corr(e_i,t-1, e_j,t)
        theta = np.tanh(5 * (L - L.T))                # skew-symmetric; > 0: i leads j
        with np.errstate(invalid="ignore", divide="ignore"):
            A = np.nan_to_num(np.abs(np.corrcoef(X.T)))
        w = np.where((theta > tau_phase) & (A > tau_sim), A * np.sin(2 * np.pi * q * theta), 0.0)
        w = w / (w.sum(0, keepdims=True) + 1e-9)
        for k in range(step):
            if t + k < len(E):
                out[t + k] = vals[t + k] @ w - vals[t + k]
    return pd.DataFrame(out, index=E.index, columns=E.columns)


def levy_area(md: MarketData, n: int = 20) -> pd.DataFrame:
    c, v = md.stocks.close, md.stocks.volume
    lr = np.log(c).diff()
    flow = np.sign(lr).fillna(0) * v / v.rolling(60, min_periods=20).mean()    # signed relative volume
    dp = lr / lr.rolling(60, min_periods=20).std()
    df = flow / flow.rolling(60, min_periods=20).std()
    # Levy area of the path (cumP, cumF) over the last n steps: 0.5 * sum(P_{k-1} dF_k - F_{k-1} dP_k)
    cp, cf = dp.fillna(0).cumsum(), df.fillna(0).cumsum()
    a = 0.5 * (cp.shift(1) * df - cf.shift(1) * dp)
    # translate to window-relative path: subtract the starting point's contribution
    s_a = a.rolling(n).sum()
    p0, f0 = cp.shift(n), cf.shift(n)
    corr = 0.5 * (p0 * (cf - f0) - f0 * (cp - p0))
    P = s_a - corr
    return P


def v5_features(md: MarketData, index: pd.MultiIndex) -> pd.DataFrame:
    eps, eps_s = residuals(md)
    raw = {f"rev{n}": -eps_s.rolling(n).sum() for n in (1, 3, 5)}
    ll = lead_lag_spread(eps_s)
    raw["leadlag1"] = ll
    raw["leadlag3"] = ll.rolling(3).sum()
    raw["levy_pf20"] = levy_area(md, 20)
    cols = {k: (2 * v.rank(axis=1, pct=True) - 1) for k, v in raw.items()}
    long = pd.concat({k: v.stack(future_stack=True) for k, v in cols.items()}, axis=1)
    long.index.names = ["date", "ticker"]
    return long.reindex(index).astype("float32")
