"""Oracle view of the edge: what a perfect (or partly informed) forecaster could earn after Toss fees, at each
trading interval, and which observable signals point the same way the oracle does.

    python -m qts.research.oracle            -> reports/stacking/ORACLE.md (+ csv)

The oracle uses future returns and is never a strategy; it calibrates targets:
  * IC map   : Sharpe after fees as a function of forecast quality (IC) and holding period
  * timing   : value of knowing the market's direction (QQQ vs T-bills) at each horizon
  * profile  : what the oracle's picks looked like at decision time (reverse engineering)
  * signal IC: each observable signal's rank IC with forward returns by horizon, period and regime
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import REPORTS_DIR
from .panel import HORIZONS, build_panel, row_rank_corr
from .sim import open_returns, simulate, top_k_weights

OUT = REPORTS_DIR / "stacking"
START = "2013-01-02"       # first date with >= 3y history for every model in the experiments
PERIODS = {"2013-16": ("2013-01-01", "2016-12-31"), "2017-20": ("2017-01-01", "2020-12-31"),
           "2021-26": ("2021-01-01", None)}


def zrank(x: pd.DataFrame) -> pd.DataFrame:
    r = x.rank(axis=1, pct=True)
    return (r - r.mean(axis=1).values[:, None]) / r.std(axis=1).values[:, None]


def decision_dates(P, every: int, start=START):
    d = P.dates[P.dates >= start]
    return d[::every]


def ic_table(P) -> pd.DataFrame:
    rows = []
    for name, s in P.sig.items():
        for h in HORIZONS:
            ic = row_rank_corr(s, P.fwd_ex[h]).loc[START:].dropna()
            samp = ic.iloc[::h]
            row = dict(signal=name, h=h, ic=ic.mean(), t=samp.mean() / samp.std() * np.sqrt(len(samp)),
                       hit=(ic > 0).mean())
            for k, (a, b) in PERIODS.items():
                row[f"ic {k}"] = ic.loc[a:b].mean()
            reg = P.regime.reindex(ic.index)
            for g in ("bull", "transition", "shock"):
                row[f"ic {g}"] = ic[reg == g].mean()
            rows.append(row)
    return pd.DataFrame(rows)


def ic_map(P, oo, rf, k: int = 15, seeds: int = 4) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(11)
    for H in HORIZONS:
        dates = decision_dates(P, H)
        z = zrank(P.fwd_ex[H].loc[dates])
        for target in (1.0, 0.20, 0.10, 0.06, 0.04, 0.02):
            sig = 0.0 if target >= 1 else np.sqrt(1 / target ** 2 - 1)
            acc = []
            for s in range(1 if target >= 1 else seeds):
                score = z + sig * pd.DataFrame(rng.standard_normal(z.shape), index=z.index, columns=z.columns)
                score = score.where(z.notna())
                ic = row_rank_corr(score, P.fwd_ex[H].loc[dates]).mean()
                w = top_k_weights(score, k, dates)
                net = simulate(w, oo, rf, start=dates[0])["stats"]
                gross = simulate(w, oo, rf, start=dates[0], cost=0.0)["stats"]
                acc.append(dict(ic=ic, sharpe=net["sharpe"], cagr=net["cagr"], sharpe_gross=gross["sharpe"],
                                turnover=net["turnover"], mdd=net["max_drawdown"]))
            m = pd.DataFrame(acc).mean()
            rows.append(dict(holding_days=H, ic_target=target, **m.to_dict()))
    return pd.DataFrame(rows)


def timing_map(P, etf_oo, rf) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(5)
    q = P.etf_open["QQQ"]
    shy = P.etf_open["SHY"]
    for H in HORIZONS:
        dates = decision_dates(P, H)
        fq = (q.shift(-(H + 1)) / q.shift(-1) - 1).loc[dates]
        fs = (shy.shift(-(H + 1)) / shy.shift(-1) - 1).loc[dates]
        up = (fq > fs).astype(float)
        for acc in (1.0, 0.70, 0.60, 0.55, 0.50):
            res = []
            for s in range(1 if acc >= 1 else 6):
                flip = rng.random(len(up)) > acc
                x = np.where(flip, 1 - up.values, up.values)
                w = pd.DataFrame({"QQQ": x}, index=dates)
                res.append(simulate(w, etf_oo, rf, start=dates[0])["stats"])
            m = pd.DataFrame(res)[["sharpe", "cagr", "max_drawdown", "turnover"]].mean()
            rows.append(dict(holding_days=H, accuracy=acc, **m.to_dict()))
        bh = simulate(pd.DataFrame({"QQQ": 1.0}, index=dates[:1]), etf_oo, rf, start=dates[0])["stats"]
        rows.append(dict(holding_days=H, accuracy="buy&hold", sharpe=bh["sharpe"], cagr=bh["cagr"],
                         max_drawdown=bh["max_drawdown"], turnover=bh["turnover"]))
    return pd.DataFrame(rows)


def oracle_profile(P, H: int = 20, k: int = 10) -> pd.DataFrame:
    """Average signal value (cross-sectional rank in [-1, 1]) of the oracle's top-k picks at decision time,
    against the oracle's bottom-k: the observable fingerprint of future winners."""
    dates = decision_dates(P, 5)
    f = P.fwd_ex[H].loc[dates]
    rk = f.rank(axis=1, ascending=False)
    n = f.notna().sum(axis=1)
    top = rk.le(k)
    bot = rk.gt(n.values[:, None] - k)
    rows = []
    for name, s in P.sig.items():
        v = s.loc[dates]
        rows.append(dict(signal=name, winners=v.where(top).stack().mean(), losers=v.where(bot).stack().mean()))
    out = pd.DataFrame(rows)
    out["gap"] = out.winners - out.losers
    return out.sort_values("gap", key=abs, ascending=False)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    P = build_panel()
    oo = open_returns(P.open_)
    etf_oo = open_returns(P.etf_open)
    rf = etf_oo["SHY"].fillna(0.0)
    ict = ic_table(P)
    ict.to_csv(OUT / "signal_ic.csv", index=False)
    prof = oracle_profile(P)
    prof.to_csv(OUT / "oracle_profile.csv", index=False)
    tm = timing_map(P, etf_oo, rf)
    tm.to_csv(OUT / "oracle_timing.csv", index=False)
    im = ic_map(P, oo, rf)
    im.to_csv(OUT / "oracle_ic_map.csv", index=False)
    pd.set_option("display.width", 220)
    print(im.round(3).to_string())
    print(tm.round(3).to_string())
    print(prof.head(15).round(3).to_string())
    top = ict.assign(abs_t=ict.t.abs()).sort_values("abs_t", ascending=False)
    print(top.head(30).drop(columns="abs_t").round(3).to_string())


if __name__ == "__main__":
    main()
