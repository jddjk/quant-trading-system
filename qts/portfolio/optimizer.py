"""Convex portfolio construction (cvxpy, CLARABEL/OSQP).

max  alpha'w - lambda_cov * w' Sigma w - lambda_tail * cvar'w - c'|w - w_prev|
s.t. sum(w) = E (regime equity budget), 0 <= w_i <= cap_i
"""
from __future__ import annotations

import cvxpy as cp
import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf

from ..config import CFG, RegimeBand


def shrunk_cov(returns: pd.DataFrame, horizon: int) -> np.ndarray:
    R = returns.fillna(0.0).values
    return LedoitWolf().fit(R).covariance_ * horizon


def optimize_equity(sc: pd.DataFrame, returns: pd.DataFrame, w_prev: pd.Series, budget: float,
                    band: RegimeBand, cost_rate: pd.Series, risk_mult: float = 1.0,
                    beta: pd.Series | None = None, beta_cap: float | None = None,
                    cov_fn=None, wdro_eps: float = 0.0) -> pd.Series:
    if budget <= 1e-6 or sc.empty:
        return pd.Series(dtype=float)
    cand = sc.sort_values("alpha", ascending=False).index[:CFG.n_candidates]
    held = [t for t in w_prev.index if w_prev[t] > 0 and t in sc.index]
    names = list(dict.fromkeys(list(cand) + held))
    s = sc.loc[names]
    caps = s["cap"].values.copy()
    if caps.sum() < budget:                    # not enough capacity -> scale caps up
        caps *= budget / caps.sum() * 1.01
    Sigma = (cov_fn or shrunk_cov)(returns[names].iloc[-126:], CFG.horizon)
    wp = w_prev.reindex(names).fillna(0.0).values
    c = cost_rate.reindex(names).fillna(10e-4).values
    w = cp.Variable(len(names))
    obj = (s["alpha"].values @ w
           - band.lambda_cov * risk_mult * cp.quad_form(w, cp.psd_wrap(Sigma))
           - band.lambda_tail * risk_mult * (s["cvar"].values @ w)
           - CFG.turnover_aversion * c @ cp.abs(w - wp))
    if wdro_eps > 0:   # Wasserstein-DRO worst-case penalty (v4 plan sec. 4)
        obj = obj - wdro_eps * cp.norm(w, 2)
    cons = [cp.sum(w) == budget, w >= 0, w <= caps]
    if beta is not None and beta_cap is not None:
        b = beta.reindex(names).fillna(1.0).clip(0.2, 3.0).values
        # if even the lowest-beta names cannot meet the cap, relax to what is feasible
        cap_eff = max(beta_cap, float(np.sort(b)[: max(1, int(np.ceil(budget / caps.max())))].mean()) + 0.05)
        cons.append(b @ w <= cap_eff * budget)
    prob = cp.Problem(cp.Maximize(obj), cons)
    try:
        prob.solve(solver=cp.CLARABEL)
    except Exception:
        prob.solve(solver=cp.OSQP)
    if w.value is None:                        # fallback: alpha-ranked equal weight
        k = max(1, int(np.ceil(budget / CFG.w_max_base)))
        return pd.Series(budget / k, index=list(cand[:k]))
    out = pd.Series(np.clip(w.value, 0, None), index=names)
    out[out < 1e-4] = 0.0
    return out[out > 0] * budget / out.sum()
