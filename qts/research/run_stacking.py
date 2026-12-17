"""Signal-stacking experiment: a-priori candidate list, selection on 2013-2020 only, 2021-2026 held out.

    python -m qts.research.run_stacking          -> reports/stacking/stacking_results.csv, navs.csv, weights_*.csv
"""
from __future__ import annotations

import math
import time

import numpy as np
import pandas as pd

from ..backtest.metrics import perf
from .oracle import OUT, START
from .panel import build_panel
from .sim import open_returns, simulate
from .stacking import Spec, run_spec

SELECT = ("2013-01-01", "2020-12-31")      # choose here ...
HOLDOUT = ("2021-01-01", None)            # ... report here, untouched by the choice

MOMENTUM_TREND = "mom12_1,ret126,group_mom63,align_A"


def candidates() -> list[Spec]:
    S = Spec
    return [
        # references
        S("B1 momentum 12-1 (single)", stacker="single:mom12_1"),
        S("B2 momentum+trend, equal weights", stacker=f"equal:{MOMENTUM_TREND}"),
        # stackers, monthly
        S("S1 IC-weighted", stacker="ic"),
        S("S2 hedge (EW IC, hl 1y)", stacker="hedge"),
        S("S3 regime-conditional IC", stacker="ic_regime"),
        S("S4 ridge stack", stacker="ridge"),
        # slower: learn on 60-day labels, rebalance every 60 days
        S("S1-60 IC-weighted, 60d", stacker="ic", H=60, every=60),
        S("S3-60 regime IC, 60d", stacker="ic_regime", H=60, every=60),
        S("S4-60 ridge, 60d", stacker="ridge", H=60, every=60),
        # turnover control and event-driven timing
        S("S3-h regime IC + hysteresis", stacker="ic_regime", k_exit=35),
        S("S3-e regime IC, event-driven", stacker="ic_regime", every=60, event=True, k_exit=35),
        S("S4-e ridge, event-driven", stacker="ridge", every=60, event=True, k_exit=35),
        S("S1-e IC, event-driven", stacker="ic", every=60, event=True, k_exit=35),
        # risk shaping on the event-driven regime stacker
        S("S3-e + inverse-vol", stacker="ic_regime", every=60, event=True, k_exit=35, weighting="invvol"),
        S("S3-e + vol target 20%", stacker="ic_regime", every=60, event=True, k_exit=35, vol_target=0.20),
        S("S4-e + vol target 20%", stacker="ridge", every=60, event=True, k_exit=35, vol_target=0.20),
    ]


def candidates_round2() -> list[Spec]:
    """Round 2, designed after round 1 (2013-20 only) and the oracle map: keep diversification, tilt it."""
    S = Spec
    T = dict(weighting="tilt", H=60, every=60)
    return [
        S("T1 IC tilt 60d", stacker="ic", **T),
        S("T2 regime IC tilt 60d", stacker="ic_regime", **T),
        S("T3 ridge tilt 60d", stacker="ridge", **T),
        S("T4 regime IC tilt 60d, strong", stacker="ic_regime", tilt=2.0, **T),
        S("T5 regime IC tilt, event (regime change)", stacker="ic_regime", weighting="tilt", H=60, every=60,
          event=True),
        S("T6 T5 + vol target 18%", stacker="ic_regime", weighting="tilt", H=60, every=60, event=True,
          vol_target=0.18),
        S("T7 regime IC top-40 60d", stacker="ic_regime", H=60, every=60, k=40),
        S("T8 regime IC top-40 inverse-vol 60d", stacker="ic_regime", H=60, every=60, k=40, weighting="invvol"),
        S("T9 momentum+trend tilt 60d", stacker=f"equal:{MOMENTUM_TREND}", **T),
    ]


def deflated_sharpe(sr: float, sr_trials: np.ndarray, n_obs: int, skew: float = 0.0, kurt: float = 3.0) -> float:
    """Bailey & Lopez de Prado (2014): probability that the true Sharpe > the best of N trials by luck."""
    from statistics import NormalDist
    nd = NormalDist()
    N = len(sr_trials)
    if N < 2:
        return float("nan")
    v = np.var(sr_trials, ddof=1)
    e = 0.5772156649
    sr0 = math.sqrt(v) * ((1 - e) * nd.inv_cdf(1 - 1 / N) + e * nd.inv_cdf(1 - 1 / (N * math.e)))
    srd, sr0d = sr / math.sqrt(252), sr0 / math.sqrt(252)          # daily units
    z = (srd - sr0d) * math.sqrt(n_obs - 1) / math.sqrt(1 - skew * srd + (kurt - 1) / 4 * srd ** 2)
    return nd.cdf(z)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    P = build_panel()
    signals = sorted(P.sig)
    stock_oo = open_returns(P.open_)
    etf_oo = open_returns(P.etf_open)
    oo = pd.concat([stock_oo, etf_oo[["SHY"]]], axis=1)
    rf = etf_oo["SHY"].fillna(0.0)
    daily = P.open_.pct_change(fill_method=None)
    books, ridges, rows, navs = {}, {}, {}, {}
    ew = pd.DataFrame(1.0, index=P.dates[P.dates >= START][::20], columns=P.tickers).where(
        P.sig["ret5"].loc[P.dates[P.dates >= START][::20]].notna(), 0.0)
    ew = ew.div(ew.sum(axis=1), axis=0)
    navs["EW universe (monthly)"] = simulate(ew, oo, rf, start=START)["nav"]
    for spec in candidates() + candidates_round2():
        t0 = time.time()
        T, W = run_spec(spec, P, signals, START, books, ridges, daily)
        r = simulate(T, oo, rf, start=START)
        navs[spec.name] = r["nav"]
        rows[spec.name] = dict(turnover=r["stats"]["turnover"], rebalances_per_year=len(T) / (len(r["nav"]) / 252))
        W.to_csv(OUT / f"weights_{spec.name.split()[0]}.csv")
        print(f"{spec.name:38s} {time.time()-t0:5.0f}s sharpe {r['stats']['sharpe']:.2f}", flush=True)
    navs = pd.DataFrame(navs)
    for k in navs:
        full = perf(navs[k], rf)
        sel = perf(navs[k].loc[SELECT[0]:SELECT[1]], rf)
        ho = perf(navs[k].loc[HOLDOUT[0]:], rf)
        rows.setdefault(k, {}).update({
            "cagr": full["cagr"], "sharpe": full["sharpe"], "mdd": full["max_drawdown"],
            "sharpe 2013-20": sel["sharpe"], "cagr 2013-20": sel["cagr"],
            "sharpe 2021-26": ho["sharpe"], "cagr 2021-26": ho["cagr"], "mdd 2021-26": ho["max_drawdown"]})
    ewr = navs["EW universe (monthly)"].pct_change()
    for k in navs:
        act = (navs[k].pct_change() - ewr).dropna()
        for tag, (a, b_) in (("2013-20", SELECT), ("2021-26", HOLDOUT)):
            x = act.loc[a:b_] if b_ else act.loc[a:]
            rows[k][f"IR vs EW {tag}"] = x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else np.nan
    table = pd.DataFrame(rows).T
    stackers = [s.name for s in candidates() + candidates_round2() if s.name[0] in "ST"]
    best = table.loc[stackers, "sharpe 2013-20"].idxmax()
    sel_nav = navs[best].loc[SELECT[0]:SELECT[1]]
    r = sel_nav.pct_change().dropna()
    table["chosen"] = ""
    table.loc[best, "chosen"] = "selected on 2013-20"
    dsr = deflated_sharpe(table.loc[best, "sharpe 2013-20"], table.loc[stackers, "sharpe 2013-20"].to_numpy(float),
                          len(r), float(r.skew()), float(r.kurt() + 3))
    table.to_csv(OUT / "stacking_results.csv")
    navs.to_csv(OUT / "stacking_navs.csv")
    pd.set_option("display.width", 250)
    print(table.round(3).to_string())
    print(f"\nselected on 2013-20: {best}; deflated Sharpe probability over {len(stackers)} trials: {dsr:.2f}")


if __name__ == "__main__":
    main()
