"""Walk-forward validation of the leveraged / inverse ETF screener (monthly, 2008-2026, only past data each time).

Product returns are rebuilt from each index with daily reset (exact volatility decay), T-bill financing and fees,
so all 68 products have the same history length. Checks:
  * rank correlation (IC) between the score and the next month's product return
  * shortlist (top 5 trend-aligned, equal weight, monthly) vs. all products, all trend-aligned products, QQQ, TQQQ
  * calibration: how often the next month's return fell inside the bear..bull (25th..75th percentile) range
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .catalog import PRODUCTS
from .model import FEE, H1M, load, screen, states


def synthetic(px: pd.DataFrame, rf: pd.Series) -> pd.DataFrame:
    out = {}
    for p, m in PRODUCTS.items():
        r = px[m["underlying"]].pct_change()
        L = m["leverage"]
        pr = L * r - (L - 1) * rf / 252 - FEE / 252
        out[p] = (1 + pr.fillna(0)).cumprod().where(px[m["underlying"]].notna())
    return pd.DataFrame(out)


def run(start="2008-01-01", out="reports/letf_screen"):
    from pathlib import Path
    Path(out).mkdir(parents=True, exist_ok=True)
    data = load()
    px, rf = data["px"], data["rf"]
    data["_states"] = states(px, data["regime"])
    prod = synthetic(px, rf)
    dates = px.index[(px.index >= start)]
    months = pd.Series(dates, index=dates).groupby(dates.to_period("M")).last().values
    rows, ics, cover, picks = [], [], [], {}
    for i, d in enumerate(months[:-1]):
        d = pd.Timestamp(d)
        nxt = pd.Timestamp(months[i + 1])
        sc = screen(data, asof=d)
        p0, p1 = prod.loc[d], prod.loc[nxt]
        sc["realized"] = (p1.reindex(sc["ticker"]).values / p0.reindex(sc["ticker"]).values) - 1
        sc = sc.dropna(subset=["realized", "score"])
        if len(sc) < 10:
            continue
        ics.append(sc["score"].corr(sc["realized"], method="spearman"))
        cover.append(((sc["realized"] >= sc["bear_1m"]) & (sc["realized"] <= sc["bull_1m"])).mean())
        top = sc[sc["shortlist"]].head(5)
        picks[d] = list(top["ticker"])
        al = sc[sc["favourable"] & (sc["exp_1m"] > 0)]
        lng = al[al["leverage"] > 0]
        broad = lng[lng["underlying"].isin(["QQQ", "SPY", "DIA", "IWM"])]
        var = dict(top5_long=lng.head(5)["realized"].mean() if len(lng) else 0.0,
                   top3_long=lng.head(3)["realized"].mean() if len(lng) else 0.0,
                   top5_long_2x=lng[lng["leverage"] == 2].head(5)["realized"].mean() if len(lng) else 0.0,
                   top5_inverse=al[al["leverage"] < 0].head(5)["realized"].mean() if (al["leverage"] < 0).any() else 0.0,
                   top2_broad=broad.head(2)["realized"].mean() if len(broad) else 0.0,
                   lowvol5_long=lng.nsmallest(5, "index_vol")["realized"].mean() if len(lng) else 0.0)
        var = {k: (0.0 if v != v else v) for k, v in var.items()}
        rows.append(dict(date=nxt, shortlist=top["realized"].mean() if len(top) else 0.0,
                         all=sc["realized"].mean(), aligned=sc[sc["favourable"]]["realized"].mean(),
                         long_only_aligned=sc[sc["favourable"] & (sc["leverage"] > 0)]["realized"].mean(),
                         qqq=px["QQQ"].loc[nxt] / px["QQQ"].loc[d] - 1, tqqq=p1["TQQQ"] / p0["TQQQ"] - 1,
                         ic=ics[-1], coverage=cover[-1], n_picks=len(top), **var))
    R = pd.DataFrame(rows).set_index("date")
    turn = [len(set(picks[a]) ^ set(picks[b])) / 10 for a, b in zip(list(picks)[:-1], list(picks)[1:])]
    cost = 2 * 0.003 * np.mean(turn) if turn else 0.0                # 0.3% per trade, both sides
    R["shortlist_net"] = R["shortlist"] - cost
    stats = {}
    for c in ("shortlist_net", "shortlist", "top5_long", "top3_long", "top5_long_2x", "top5_inverse", "top2_broad",
              "lowvol5_long", "aligned", "long_only_aligned", "all", "qqq", "tqqq"):
        r = R[c].fillna(0)
        nav = (1 + r).cumprod()
        yrs = len(r) / 12
        stats[c] = dict(cagr=nav.iloc[-1] ** (1 / yrs) - 1, vol=r.std() * np.sqrt(12),
                        sharpe=r.mean() / r.std() * np.sqrt(12) if r.std() else np.nan,
                        mdd=(nav / nav.cummax() - 1).min(), hit=(r > 0).mean())
    S = pd.DataFrame(stats).T
    ic = pd.Series(ics)
    summary = dict(mean_ic=ic.mean(), ic_t=ic.mean() / ic.std() * np.sqrt(len(ic)), months=len(ic),
                   coverage_25_75=float(np.mean(cover)), monthly_turnover=float(np.mean(turn)) if turn else 0.0)
    R.to_csv(f"{out}/monthly.csv")
    S.to_csv(f"{out}/summary.csv")
    pd.Series(summary).to_csv(f"{out}/skill.csv")
    print(S.round(3).to_string())
    print({k: round(v, 3) for k, v in summary.items()})
    return S, summary
