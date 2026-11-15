"""Accumulating TQQQ monthly: which rules work, tested from different start years (1999-2026).

    python -m qts.analysis.tqqq_dca   -> reports/TQQQ_DCA.md data (reports/tqqq_dca/)

TQQQ / QLD before their launch are rebuilt from QQQ with the exact daily reset, T-bill financing and calibrated fees
(reports/MACRO_LETF.md). $1,000 is added on the first trading day of each month; every trade costs 0.3%.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..macro_letf.data import build

FEE = 0.003


def series():
    d = build()
    q = d["und"]["nasdaq100"].dropna()
    rf = d["rf"].reindex(q.index).fillna(0)
    rq = q.pct_change().fillna(0)
    tq = d["prod"]["nasdaq100"].reindex(q.index)
    qld = (1 + (2 * rq - rf - 0.0105 / 252)).cumprod()
    cash = (1 + rf).cumprod()
    return pd.DataFrame(dict(QQQ=q, TQQQ=tq, QLD=qld, CASH=cash)).dropna()


def simulate(P: pd.DataFrame, start, end=None, rule="hold", asset="TQQQ", monthly=1000.0):
    P = P.loc[start:end]
    q = P["QQQ"]
    ma = q.rolling(200, min_periods=150).mean()
    full = P.copy()
    # use the whole history for the moving average / volatility (known at each date)
    base = series_cache["P"]
    ma = base["QQQ"].rolling(200, min_periods=150).mean().reindex(P.index)
    vol = np.log(base["TQQQ"]).diff().rolling(20, min_periods=15).std().reindex(P.index) * np.sqrt(252)
    hi52 = base["QQQ"].rolling(252, min_periods=100).max().reindex(P.index)
    ret = P.pct_change().fillna(0)
    units = {"A": 0.0, "C": 0.0}          # dollar values in the asset and in cash
    invested, rows, last_m, pending = 0.0, [], None, None
    for i, d in enumerate(P.index):
        units["A"] *= 1 + ret.at[d, asset]
        units["C"] *= 1 + ret.at[d, "CASH"]
        new_month = d.month != last_m
        last_m = d.month
        if new_month:
            invested += monthly
            units["C"] += monthly
        up = bool(q.at[d] > ma.at[d]) if np.isfinite(ma.at[d]) else True
        tot = units["A"] + units["C"]
        tgt = None                                   # target asset value
        if rule == "hold":
            if new_month:
                tgt = units["A"] + units["C"]       # invest everything
        elif rule == "trend":                        # hold only while QQQ is above its 200-day average
            tgt = tot if up else 0.0
        elif rule == "trend_vol":                    # + size to 45% volatility (macro_trend_tqqq core)
            w = min(1.0, 0.45 / max(float(vol.at[d]), 0.05)) if np.isfinite(vol.at[d]) else 1.0
            tgt = tot * w if up else 0.0
        elif rule == "mix50":                        # 50% TQQQ / 50% T-bills, rebalanced each quarter
            if new_month and d.month in (1, 4, 7, 10):
                tgt = 0.5 * tot
            elif new_month:
                tgt = units["A"] + 0.5 * monthly
        elif rule == "dip_reserve":                  # half of each month invested, half kept; reserve spent in a
            dd = q.at[d] / hi52.at[d] - 1 if np.isfinite(hi52.at[d]) else 0.0    # 20%+ Nasdaq drawdown
            if dd < -0.20:
                tgt = tot
            elif new_month:
                tgt = units["A"] + 0.5 * monthly
        if tgt is not None:
            diff = tgt - units["A"]
            if abs(diff) > 0.05 * max(tot, 1) or (rule == "hold" and new_month) or (tgt == 0 and units["A"] > 0):
                cost = abs(diff) * FEE
                units["A"] += diff
                units["C"] -= diff + cost
        rows.append((d, units["A"] + units["C"], invested))
    df = pd.DataFrame(rows, columns=["date", "value", "invested"]).set_index("date")
    return df


series_cache: dict = {}


def irr(df: pd.DataFrame) -> float:
    flows = df["invested"].diff().fillna(df["invested"].iloc[0])
    t = (df.index - df.index[0]).days / 365.25
    v = df["value"].iloc[-1]
    T = t[-1]
    lo, hi = -0.99, 3.0
    for _ in range(100):
        r = (lo + hi) / 2
        fv = float((flows * (1 + r) ** (T - t)).sum())
        lo, hi = (r, hi) if fv < v else (lo, r)
    return r


def stats(df):
    v, inv = df["value"], df["invested"]
    return dict(final=v.iloc[-1], invested=inv.iloc[-1], multiple=v.iloc[-1] / inv.iloc[-1], irr=irr(df),
                max_dd=(v / v.cummax() - 1).min(), worst_vs_invested=(v / inv - 1).min(),
                months_below_invested=int(((v / inv) < 1).resample("ME").last().sum()))


def run(out="reports/tqqq_dca"):
    from pathlib import Path
    Path(out).mkdir(parents=True, exist_ok=True)
    P = series()
    series_cache["P"] = P
    starts = ["2000-01-01", "2003-01-01", "2007-01-01", "2009-03-01", "2012-01-01", "2015-01-01", "2018-01-01",
              "2021-01-01"]
    rules = [("QQQ 1x, buy & hold", "hold", "QQQ"), ("QLD 2x, buy & hold", "hold", "QLD"),
             ("TQQQ 3x, buy & hold", "hold", "TQQQ"), ("TQQQ, only above the 200-day average", "trend", "TQQQ"),
             ("TQQQ, 200-day + volatility sizing", "trend_vol", "TQQQ"),
             ("50% TQQQ / 50% T-bills, quarterly rebalance", "mix50", "TQQQ"),
             ("TQQQ, half kept in reserve for 20%+ dips", "dip_reserve", "TQQQ")]
    rows = []
    for s in starts:
        for label, rule, asset in rules:
            for horizon, end in (("to 2026", None), ("10 years", str(pd.Timestamp(s) + pd.DateOffset(years=10)))):
                if horizon == "10 years" and pd.Timestamp(end) > P.index[-1]:
                    continue
                df = simulate(P, s, end, rule, asset)
                rows.append(dict(start=s[:7], horizon=horizon, rule=label, **stats(df)))
                print(f"{s[:7]} {horizon:8s} {label:46s} IRR {rows[-1]['irr']:+.1%} x{rows[-1]['multiple']:.1f} "
                      f"DD {rows[-1]['max_dd']:.0%}", flush=True)
    T = pd.DataFrame(rows)
    T.to_csv(f"{out}/cohorts.csv", index=False)
    return T


if __name__ == "__main__":
    run()
