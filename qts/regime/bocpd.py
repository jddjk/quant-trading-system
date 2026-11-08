"""Bayesian Online Changepoint Detection (Adams & MacKay 2007).

Normal-Gamma conjugate model on daily returns, constant hazard. Returns the
posterior mass on short run lengths (r_t <= short), i.e. "a changepoint
happened recently" probability.
"""
from __future__ import annotations

import numpy as np
from scipy.special import gammaln


def bocpd_short_run_prob(x: np.ndarray, hazard: float = 1 / 250, max_run: int = 400,
                         short: int = 10, mu0=0.0, kappa0=1.0, alpha0=1.0, beta0=None) -> np.ndarray:
    x = np.asarray(x, float)
    x = np.where(np.isfinite(x), x, 0.0)
    if beta0 is None:
        beta0 = np.nanvar(x[:250]) if len(x) > 50 else 1e-4
    R = np.array([1.0])
    mu, ka, al, be = (np.array([v]) for v in (mu0, kappa0, alpha0, beta0))
    out = np.zeros(len(x))
    for t, xt in enumerate(x):
        # Student-t predictive
        df = 2 * al
        scale2 = be * (ka + 1) / (al * ka)
        logp = (gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * np.log(np.pi * df * scale2)
                - (df + 1) / 2 * np.log1p((xt - mu) ** 2 / (df * scale2)))
        pred = np.exp(logp - logp.max())
        growth = R * pred * (1 - hazard)
        cp = (R * pred * hazard).sum()
        R = np.append(cp, growth)
        R /= R.sum()
        mu_n = (ka * mu + xt) / (ka + 1)
        be_n = be + ka * (xt - mu) ** 2 / (2 * (ka + 1))
        mu = np.append(mu0, mu_n)
        ka = np.append(kappa0, ka + 1)
        al = np.append(alpha0, al + 0.5)
        be = np.append(beta0, be_n)
        if len(R) > max_run:
            R, mu, ka, al, be = (a[:max_run] for a in (R, mu, ka, al, be))
            R /= R.sum()
        out[t] = R[:short + 1].sum()
    return out
