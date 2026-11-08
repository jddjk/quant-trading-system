"""Popular leveraged index ETFs vs our strategies: lump sum, monthly DCA, and 40 years of simulated history.

    python -m qts.analysis.leveraged_funds   ->  reports/LEVERAGED_FUNDS.md (+ csv, png)

Synthetic daily-reset fund: r_L = L * r_index - (L - 1) * r_tbill - fee / 252   (fee 0.95%/yr), which is how
2x/3x ETFs work (they borrow (L-1) x NAV at roughly the T-bill rate and charge ~0.9-1% a year).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..backtest.metrics import perf
from ..backtest.report import INK, INK2, SURF, BASE, _style
from ..config import REPORTS_DIR
from ..data.store import load_market_data

START, END = "2016-01-04", None
FUNDS = {"QLD (2x Nasdaq-100)": "QLD", "TQQQ (3x Nasdaq-100)": "TQQQ", "SSO (2x S&P 500)": "SSO",
         "UPRO (3x S&P 500)": "UPRO", "SOXL (3x semiconductors)": "SOXL"}
STRATS = {"v5_deep_100": ("deep_eval/navs.csv", "D2 v3 structure, deep only"),
          "v5_deep_ens_130": ("deep_eval/navs.csv", "D3 risk1 structure (130%), deep ensemble"),
          "v3_alpha_trend": ("risk_tiers/navs.csv", "v3_alpha_trend"),
          "v4_risk1_130": ("risk_tiers/navs.csv", "v4_risk1_130")}


def metrics(nav: pd.Series, rf: pd.Series) -> dict:
    nav = nav.dropna()
    p, a, b = perf(nav, rf), perf(nav.loc[:"2020-12-31"], rf), perf(nav.loc["2021-01-01":], rf)
    yr = nav.resample("YE").last().pct_change()
    dd = lambda s, e: float((nav.loc[s:e] / nav.loc[s:e].cummax() - 1).min())
    return {"CAGR": p["cagr"], "Sharpe": p["sharpe"], "Max DD": p["max_drawdown"], "Calmar": p["calmar"],
            "CAGR 16-20": a["cagr"], "CAGR 21-26": b["cagr"], "2022": float(yr.get(pd.Timestamp("2022-12-31"))),
            "COVID DD": dd("2020-02-01", "2020-04-30"), "$100k ->": nav.iloc[-1] / nav.iloc[0] * 1e5}


def dca(nav: pd.Series, amount: float = 1000.0) -> dict:
    """Invest `amount` on the first trading day of every month; returns money-weighted results."""
    nav = nav.dropna()
    buy_days = nav.groupby(nav.index.to_period("M")).head(1).index
    units = pd.Series(0.0, index=nav.index)
    units.loc[buy_days] = amount / nav.loc[buy_days]
    held = units.cumsum()
    value = held * nav
    invested = pd.Series(0.0, index=nav.index)
    invested.loc[buy_days] = amount
    invested = invested.cumsum()
    # money-weighted annual return (IRR) by bisection on monthly cash flows
    flows = [(d, -amount) for d in buy_days] + [(nav.index[-1], float(value.iloc[-1]))]
    t0 = nav.index[0]

    def npv(r):
        return sum(cf / (1 + r) ** ((d - t0).days / 365.25) for d, cf in flows)
    lo, hi = -0.99, 5.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
    return {"Invested": float(invested.iloc[-1]), "Final value": float(value.iloc[-1]),
            "Multiple": float(value.iloc[-1] / invested.iloc[-1]), "IRR": mid,
            "Max DD (account)": float((value / value.cummax() - 1).min()),
            "Worst vs invested": float((value / invested - 1).min()), "_value": value, "_invested": invested}


def synthetic(index: pd.Series, tbill: pd.Series, L: int, fee: float = 0.0095) -> pd.Series:
    r = index.pct_change().fillna(0.0)
    rf = (tbill / 100 / 252).reindex(r.index).ffill().fillna(0.0)
    rl = L * r - (L - 1) * rf - fee / 252
    return (1 + rl.clip(lower=-0.999)).cumprod()


def long_history():
    import yfinance as yf
    d = yf.download(["^NDX", "^GSPC", "^IRX", "TQQQ", "UPRO"], start="1985-10-01", auto_adjust=True,
                    progress=False)["Close"].dropna(subset=["^NDX", "^GSPC"])
    out = {}
    for name, idx in (("Nasdaq-100", "^NDX"), ("S&P 500", "^GSPC")):
        for L in (1, 2, 3):
            out[f"{name} {L}x"] = synthetic(d[idx], d["^IRX"], L, fee=0.0 if L == 1 else 0.0095)
    calib = {}
    for real, idx in (("TQQQ", "^NDX"), ("UPRO", "^GSPC")):
        s = d[real].dropna()
        syn = synthetic(d[idx].loc[s.index[0]:], d["^IRX"], 3)
        yrs = len(s) / 252
        calib[real] = ((s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1, (syn.iloc[-1] / syn.iloc[0]) ** (1 / yrs) - 1,
                       float(s.pct_change().corr(syn.pct_change())), str(s.index[0].date()))
    return pd.DataFrame(out), calib


def rolling_dca(navs: pd.DataFrame, years: int = 10) -> pd.DataFrame:
    rows = []
    for y0 in range(navs.index[0].year + 1, navs.index[-1].year - years + 2):
        w = navs.loc[f"{y0}-01-01":f"{y0 + years - 1}-12-31"]
        row = {"start": y0}
        for c in w:
            row[c] = dca(w[c])["Multiple"]
        rows.append(row)
    return pd.DataFrame(rows).set_index("start")


def main():
    md = load_market_data(max_age_h=48)
    ex = md.extra.close
    end = ex.index[-1]
    rf = md.bonds.close["SHY"].pct_change()
    navs = {k: ex[t].loc[START:end] for k, t in FUNDS.items()}
    navs["QQQ"] = md.context.close["QQQ"].loc[START:end]
    navs["SPY"] = md.context.close["SPY"].loc[START:end]
    for k, (f, c) in STRATS.items():
        navs[k] = pd.read_csv(REPORTS_DIR / f, index_col=0, parse_dates=True)[c].loc[START:end]
    navs = pd.DataFrame(navs).ffill()
    lump = pd.DataFrame({k: metrics(navs[k], rf.reindex(navs.index)) for k in navs}).T
    dcas = {k: dca(navs[k]) for k in navs}
    dtab = pd.DataFrame({k: {kk: v for kk, v in r.items() if not kk.startswith("_")} for k, r in dcas.items()}).T
    hist, calib = long_history()
    roll = rolling_dca(hist, 10)
    lump_hist = pd.DataFrame({k: perf(hist[k].dropna(), None) for k in hist}).T
    windows = {"Dot-com + 2008 (DCA 2000-2012)": ("2000-01-01", "2012-12-31"),
               "Dot-com bust only (DCA 2000-2002)": ("2000-01-01", "2002-12-31"),
               "2008 crisis (DCA 2007-2009)": ("2007-01-01", "2009-12-31"),
               "Recent bull (DCA 2016-2026)": ("2016-01-01", str(end.date()))}
    wtab = pd.DataFrame({w: {k: dca(hist[k].loc[a:b])["Multiple"] for k in hist} for w, (a, b) in windows.items()})
    lump.to_csv(REPORTS_DIR / "leveraged_funds_lump.csv")
    dtab.to_csv(REPORTS_DIR / "leveraged_funds_dca.csv")
    roll.to_csv(REPORTS_DIR / "leveraged_funds_rolling_dca.csv")
    charts(dcas, roll)
    return lump, dtab, hist, lump_hist, roll, wtab, calib


def charts(dcas, roll):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"TQQQ (3x Nasdaq-100)": "#e34948", "QLD (2x Nasdaq-100)": "#eb6834", "QQQ": "#1baf7a",
              "v5_deep_100": "#2a78d6", "UPRO (3x S&P 500)": "#6250d6"}
    fig, ax = plt.subplots(figsize=(11, 4.6), facecolor=SURF)
    _style(ax)
    inv = None
    ends = []
    for k, c in colors.items():
        v = dcas[k]["_value"] / 1000
        inv = dcas[k]["_invested"] / 1000
        ax.plot(v.index, v.values, color=c, lw=2, label=k)
        ends.append([np.log10(v.iloc[-1]), k, v.iloc[-1], v.index[-1]])
    ends.sort()
    for i in range(1, len(ends)):                       # de-collide end labels (log space)
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 0.13)
    for y, k, val, x in ends:
        ax.annotate(f"{k}  ${val:,.0f}k", (x, 10 ** y), xytext=(6, 0), textcoords="offset points",
                    fontsize=8, color=INK2, va="center")
    ax.plot(inv.index, inv.values, color=INK2, lw=1.2, ls="--", label="money put in")
    ax.set_yscale("log")
    ax.set_ylabel("account value, $k (log)", color=INK2)
    ax.set_title("Investing $1,000 every month, Jan 2016 to Nov 2026", loc="left", color=INK, fontsize=12)
    ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=INK2)
    fig.subplots_adjust(right=0.8)
    fig.savefig(REPORTS_DIR / "leveraged_funds_dca.png", dpi=110, facecolor=SURF)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(11, 4.2), facecolor=SURF)
    _style(ax)
    cols = [("Nasdaq-100 1x", "#1baf7a"), ("Nasdaq-100 2x", "#eb6834"), ("Nasdaq-100 3x", "#e34948")]
    x = np.arange(len(roll))
    for i, (c, col) in enumerate(cols):
        ax.bar(x + (i - 1) * 0.27, roll[c].values, width=0.26, color=col, label=c, edgecolor=SURF, lw=0.5)
    ax.axhline(1, color=BASE, lw=1.2)
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(roll.index, fontsize=8, color=INK2, rotation=90)
    ax.set_ylabel("final value / money put in (log)", color=INK2)
    ax.set_title("10-year monthly-investing plans by start year (simulated, 1986-2026): below 1 = lost money",
                 loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK2)
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "leveraged_funds_rolling.png", dpi=110, facecolor=SURF)
    plt.close(fig)


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    lump, dtab, hist, lump_hist, roll, wtab, calib = main()
    print(lump.round(3).to_string())
    print(dtab.round(3).to_string())
    print("calibration (real CAGR, synthetic CAGR, daily corr, since):", calib)
    print(lump_hist[["cagr", "vol", "sharpe", "max_drawdown"]].round(3).to_string())
    print(roll.round(2).to_string())
    print(wtab.round(2).to_string())
