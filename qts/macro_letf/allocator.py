"""Regime-conditional allocator (RCA) for leveraged ETFs, plus the early-vs-late timing study.

At each weekly decision t, using only data before t:
  state(a, t)  = (macro quadrant at t) and/or (is asset a's underlying above its 200-day average at t)
  mu(a, s)     = mean daily LOG excess return of product a on past days in state s (compounding decay included),
                 shrunk toward a's all-days mean with a prior worth `prior_days` days
  pick         = the top `k` assets with mu > hurdle; each sized to `target_vol` (product volatility, 20 days),
                 capped at `cap`; the rest in cash (T-bills). Never more than 100% invested, no margin.
Few parameters, all fixed before looking at the 2019-2026 holdout.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import SLEEVES


@dataclass(frozen=True)
class RCAParams:
    use_macro: bool = True
    use_trend: bool = True
    k: int = 2
    hurdle: float = 0.0           # annualised log excess return required
    prior_days: int = 250
    target_vol: float = 0.0       # 0 = equal weight; e.g. 0.45 = size each product to 45% annual volatility
    cap: float = 0.6
    min_hist: int = 120           # days in a state before trusting it
    band: float = 0.05            # skip weight changes smaller than this (fewer trades)


class RCA:
    def __init__(self, d: dict, regime: pd.Series, p: RCAParams = RCAParams()):
        self.p = p
        self.names = [s.product for s in SLEEVES]
        prod = d["prod"].rename(columns={s.name: s.product for s in SLEEVES})
        self.prod = prod
        und = d["und"].rename(columns={s.name: s.product for s in SLEEVES})
        lr = np.log(prod).diff()
        lc = np.log(d["cash"]).diff().reindex(prod.index).fillna(0.0)
        self.ex = lr.sub(lc, axis=0)
        self.trend = (und > und.rolling(200, min_periods=150).mean())
        self.vol = lr.rolling(20, min_periods=15).std() * np.sqrt(252)
        self.reg = regime.reindex(prod.index).ffill()
        # state label per day and asset (known at the close of t; applies to the return of t+1)
        st = {}
        for a in self.names:
            parts = []
            if p.use_macro:
                parts.append(self.reg.astype(str))
            if p.use_trend:
                parts.append(np.where(self.trend[a], "up", "down"))
            st[a] = (pd.Series("all", index=prod.index) if not parts else
                     pd.Series(["|".join(x) for x in zip(*parts)], index=prod.index))
        self.state = pd.DataFrame(st)
        self.next_ex = self.ex.shift(-1)              # the return earned after being in state at t

    def scores(self, d) -> pd.Series:
        out = {}
        hist = self.next_ex.index < d                  # returns fully known before decision day d
        for a in self.names:
            s_now = self.state.at[d, a]
            e = self.next_ex.loc[hist, a]
            s = self.state.loc[hist, a]
            m = e.notna() & s.notna()
            e, s = e[m], s[m]
            if len(e) < 250:
                continue
            same = e[s == s_now]
            if len(same) < self.p.min_hist:
                continue
            mu_all, mu_s, n = e.mean(), same.mean(), len(same)
            out[a] = (n * mu_s + self.p.prior_days * mu_all) / (n + self.p.prior_days) * 252
        return pd.Series(out, dtype=float)

    def weights(self, d, w_now) -> dict:
        if d not in self.state.index:
            return w_now.to_dict()
        sc = self.scores(d).sort_values(ascending=False)
        pick = [a for a in sc.index if sc[a] > self.p.hurdle][: self.p.k]
        if not pick:
            tgt = {}
        elif self.p.target_vol > 0:
            tgt = {a: min(self.p.cap, self.p.target_vol / max(float(self.vol.at[d, a]), 0.05) / len(pick))
                   for a in pick}
        else:
            tgt = {a: min(self.p.cap, 1 / len(pick)) for a in pick}
        cur = {a: float(x) for a, x in w_now.items() if x > 1e-6}
        out = {}
        for a in set(tgt) | set(cur):              # no-trade band: keep small differences
            t, c = tgt.get(a, 0.0), cur.get(a, 0.0)
            out[a] = c if (abs(t - c) < self.p.band and t > 0) else t
        s = sum(out.values())
        return {a: x / s for a, x in out.items()} if s > 1 else out


def fast_rca(d: dict, regime: pd.Series, p: RCAParams, dates) -> callable:
    """Same as RCA.weights but with scores pre-computed incrementally (expanding sums per state)."""
    r = RCA(d, regime, p)
    sums: dict = {}
    allsum: dict = {}
    pos = {dd: i for i, dd in enumerate(r.prod.index)}
    last = [0]
    idx = r.prod.index

    def advance(upto):
        i0, i1 = last[0], pos[upto]
        for i in range(i0, i1):                       # add day i (its next-day return is known at i+1 <= upto)
            dd = idx[i]
            for a in r.names:
                e = r.next_ex.at[dd, a]
                s = r.state.at[dd, a]
                if not np.isfinite(e):
                    continue
                k = (a, s)
                c = sums.get(k, (0.0, 0))
                sums[k] = (c[0] + e, c[1] + 1)
                c = allsum.get(a, (0.0, 0))
                allsum[a] = (c[0] + e, c[1] + 1)
        last[0] = max(i0, i1 - 1) if i1 > 0 else 0

    def fn(dd, w_now):
        advance(dd)
        sc = {}
        for a in r.names:
            tot, n_all = allsum.get(a, (0.0, 0))
            if n_all < 250:
                continue
            s_now = r.state.at[dd, a]
            ss, n = sums.get((a, s_now), (0.0, 0))
            if n < p.min_hist:
                continue
            mu_all, mu_s = tot / n_all, ss / n
            sc[a] = (n * mu_s + p.prior_days * mu_all) / (n + p.prior_days) * 252
        sc = pd.Series(sc, dtype=float).sort_values(ascending=False)
        r.last_scores = sc
        pick = [a for a in sc.index if sc[a] > p.hurdle][: p.k]
        if not pick:
            tgt = {}
        elif p.target_vol > 0:
            tgt = {a: min(p.cap, p.target_vol / max(float(r.vol.at[dd, a]), 0.05) / len(pick)) for a in pick}
        else:
            tgt = {a: min(p.cap, 1 / len(pick)) for a in pick}
        cur = {a: float(x) for a, x in w_now.items() if x > 1e-6}
        out = {}
        for a in set(tgt) | set(cur):
            t, c = tgt.get(a, 0.0), cur.get(a, 0.0)
            out[a] = c if (abs(t - c) < p.band and t > 0) else t
        s = sum(out.values())
        return {a: x / s for a, x in out.items()} if s > 1 else out
    fn.rca = r
    return fn


# ----------------------------------------------------------------------------- timing study
TOPS = {"2007-10-09": "GFC top", "2011-04-29": "2011 top", "2015-07-20": "2015 top", "2018-09-20": "2018 top",
        "2020-02-19": "Covid top", "2021-11-19": "2022 bear top"}
BOTTOMS = {"2009-03-09": "GFC bottom", "2011-10-03": "2011 bottom", "2016-02-11": "2016 bottom",
           "2018-12-24": "2018 bottom", "2020-03-23": "Covid bottom", "2022-10-12": "2022 bottom"}
EQUITY = {"TQQQ", "UPRO", "SOXL", "TNA", "FAS", "CURE", "ERX", "EDC", "DRN"}


def timing(weights: pd.DataFrame, qqq: pd.Series) -> pd.DataFrame:
    """Days from each top until equity exposure falls below half its prior level, and the Nasdaq-100 move until
    then; days from each bottom until exposure is rebuilt, and the move missed."""
    eq = weights[[c for c in weights.columns if c in EQUITY]].sum(axis=1)
    rows = []
    for d, lab in TOPS.items():
        d = pd.Timestamp(d)
        if d < eq.index[0]:
            continue
        pre = eq.loc[:d].tail(10).mean()
        after = eq.loc[d:]
        hit = after[after < max(pre, 0.2) * 0.5]
        if pre < 0.2:
            rows.append(dict(event=lab, kind="top", exposure_before=pre, days=0, qqq_move=0.0, note="already out"))
            continue
        if len(hit):
            t = hit.index[0]
            rows.append(dict(event=lab, kind="top", exposure_before=pre, days=(t - d).days,
                             qqq_move=qqq.loc[t] / qqq.loc[d] - 1, note="cut"))
    for d, lab in BOTTOMS.items():
        d = pd.Timestamp(d)
        if d < eq.index[0]:
            continue
        cur = eq.loc[:d].tail(5).mean()
        after = eq.loc[d:]
        hit = after[after >= 0.5]
        if cur >= 0.5:
            rows.append(dict(event=lab, kind="bottom", exposure_before=cur, days=0, qqq_move=0.0,
                             note="already in"))
        elif len(hit):
            t = hit.index[0]
            rows.append(dict(event=lab, kind="bottom", exposure_before=cur, days=(t - d).days,
                             qqq_move=qqq.loc[t] / qqq.loc[d] - 1, note="re-entered"))
    return pd.DataFrame(rows)
