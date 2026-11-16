"""Aggressive leveraged + inverse ETF strategies (rebuilt 2006-2026 histories, 0.3% cost per trade).

    python -m qts.macro_letf.aggressive    -> reports/macro_letf/aggressive_summary.csv

Reported for the full period and with calendar 2022 removed (returns of 2022 skipped), as asked; the full
period is the honest estimate.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import SLEEVES, build
from .research import backtest, fred_features, macro_regime


def setup():
    d = build()
    reg = macro_regime(fred_features(d["macro"]).reindex(d["px"].index, method="ffill"))
    prod = d["prod"].rename(columns={s.name: s.product for s in SLEEVES})
    inv = d["inv"].rename(columns={"nasdaq100": "SQQQ", "semis": "SOXS", "sp500": "SPXU", "gold_miners": "DUST",
                                   "long_treasury": "TMV", "real_estate": "DRV"})
    allp = pd.concat([prod, inv], axis=1)
    und = d["und"].rename(columns={s.name: s.product for s in SLEEVES})
    return d, reg, allp, und


def make(d, reg, allp, und):
    q, sox = und["TQQQ"], und["SOXL"]
    ma200, ma50 = q.rolling(200, min_periods=150).mean(), q.rolling(50, min_periods=40).mean()
    s200 = sox.rolling(200, min_periods=150).mean()
    m63 = q / q.shift(63) - 1
    vol = np.log(allp).diff().rolling(20, min_periods=15).std() * np.sqrt(252)
    m21 = q / q.shift(21) - 1
    credit = fred_features(d["macro"]).reindex(q.index, method="ffill")["credit_chg"]

    def size(t, dd, tv):
        v = vol.at[dd, t]
        return min(1.0, tv / max(float(v), 0.05)) if np.isfinite(v) else 0.0

    def band(tgt, w, b=0.10):
        cur = {a: float(x) for a, x in w.items() if x > 1e-6}
        out = {a: (cur.get(a, 0.0) if abs(tgt.get(a, 0) - cur.get(a, 0)) < b and tgt.get(a, 0) > 0 else tgt.get(a, 0.0))
               for a in set(tgt) | set(cur)}
        s = sum(out.values())
        return {a: x / s for a, x in out.items()} if s > 1 else out

    def long_only(tv=0.45, stag=0.5, early=True):
        def fn(dd, w):
            r = reg.get(dd)
            E = size("TQQQ", dd, tv) if q[dd] > ma200[dd] else (
                0.5 * size("TQQQ", dd, tv) if early and r in ("deflation", "goldilocks") and m21[dd] > 0 else 0)
            if r == "stagflation":
                E *= stag
            return band({"TQQQ": E} if E > 0 else {}, w)
        return fn

    def long_short(tv=0.45, strict=False, short_tv=None, stag=0.5):
        stv = short_tv or tv

        def fn(dd, w):
            r = reg.get(dd)
            if q[dd] > ma200[dd]:
                E = size("TQQQ", dd, tv) * (stag if r == "stagflation" else 1.0)
                return band({"TQQQ": E}, w)
            bear = (not strict) or (ma50[dd] < ma200[dd] and m63[dd] < 0 and
                                    (r == "stagflation" or (np.isfinite(credit[dd]) and credit[dd] > 0)))
            return band({"SQQQ": size("SQQQ", dd, stv)} if bear else {}, w)
        return fn

    def semis_nasdaq(tv=0.45, short=True):
        def fn(dd, w):
            r = reg.get(dd)
            up_q, up_s = q[dd] > ma200[dd], sox[dd] > s200[dd]
            tgt = {}
            if up_q and up_s:
                tgt = {"TQQQ": 0.5 * size("TQQQ", dd, tv), "SOXL": 0.5 * size("SOXL", dd, tv)}
            elif up_q:
                tgt = {"TQQQ": size("TQQQ", dd, tv)}
            elif short and ma50[dd] < ma200[dd] and m63[dd] < 0 and (r == "stagflation" or credit[dd] > 0):
                tgt = {"SQQQ": size("SQQQ", dd, tv)}
            if r == "stagflation":
                tgt = {k: v * 0.5 if k != "SQQQ" else v for k, v in tgt.items()}
            return band(tgt, w)
        return fn

    return {
        "Buy & hold TQQQ": lambda dd, w: {"TQQQ": 1.0},
        "Buy & hold SOXL": lambda dd, w: {"SOXL": 1.0},
        "macro_trend_tqqq (long only, vol 45%)": long_only(),
        "long only, vol 70% (aggressive)": long_only(tv=0.70),
        "long only, full size (no vol sizing)": long_only(tv=9.0),
        "long/short: TQQQ above 200d, SQQQ below": long_short(),
        "long/short strict: SQQQ only in confirmed bear": long_short(strict=True),
        "long/short strict, vol 70%": long_short(tv=0.70, strict=True),
        "TQQQ+SOXL long, SQQQ strict short": semis_nasdaq(),
        "TQQQ+SOXL long only": semis_nasdaq(short=False),
    }


def stats(nav: pd.Series, rf: pd.Series, drop_years=()) -> dict:
    r = nav.pct_change().dropna()
    if drop_years:
        r = r[~r.index.year.isin(drop_years)]
    ex = r - rf.reindex(r.index).fillna(0)
    curve = (1 + r).cumprod()
    yrs = len(r) / 252
    dd = (curve / curve.cummax() - 1).min()
    cagr = curve.iloc[-1] ** (1 / yrs) - 1
    return dict(cagr=cagr, sharpe=ex.mean() / r.std() * np.sqrt(252), mdd=dd)


def run():
    d, reg, allp, und = setup()
    rf, cash = d["rf"], d["cash"]
    dates = allp.index[allp.index >= "2006-01-03"]
    rows, navs = {}, {}
    for name, fn in make(d, reg, allp, und).items():
        res = backtest(fn, allp, cash, dates)
        nav = res["nav"]
        navs[name] = nav
        full, ex22 = stats(nav, rf), stats(nav, rf, (2022,))
        ex0822 = stats(nav, rf, (2008, 2022))
        y = nav.resample("YE").last().pct_change()
        y.iloc[0] = nav.resample("YE").last().iloc[0] - 1
        y.index = y.index.year
        rows[name] = {"cagr full": full["cagr"], "sharpe full": full["sharpe"], "mdd full": full["mdd"],
                      "cagr ex-2022": ex22["cagr"], "sharpe ex-2022": ex22["sharpe"], "mdd ex-2022": ex22["mdd"],
                      "cagr ex-2008&2022": ex0822["cagr"], "2008": y.get(2008), "2020": y.get(2020),
                      "2022": y.get(2022), "2025": y.get(2025), "2026 ytd": y.get(2026),
                      "cagr 2023-26": (nav.iloc[-1] / nav.loc[:"2022-12-31"].iloc[-1]) ** (1 / 3.85) - 1,
                      "trades/yr": res["turnover"]}
    t = pd.DataFrame(rows).T
    t.to_csv("reports/macro_letf/aggressive_summary.csv")
    pd.DataFrame(navs).to_csv("reports/macro_letf/aggressive_navs.csv")
    with pd.option_context("display.width", 250):
        print((t.astype(float) * 100).round(1).drop(columns=["trades/yr"]).join(t[["trades/yr"]].astype(float).round(1)).to_string())
    return t


if __name__ == "__main__":
    run()
