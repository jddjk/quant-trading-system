"""One consolidated table of every strategy tested, computed uniformly from saved NAV series.

    python -m qts.analysis.summary   ->  reports/SUMMARY.md + reports/summary_table.csv
"""
from __future__ import annotations

import pandas as pd

from ..backtest.metrics import perf
from ..config import REPORTS_DIR
from ..data.store import load_market_data

# (label in table, csv file, column, round/family, max gross exposure, registered strategy name or "")
SOURCES = [
    ("v1 regime bands + LightGBM", "compare_navs.csv", "v1_decile_lgbm", "Round 1", "95%", "v1_decile_lgbm"),
    ("v2 v4-plan (IPCA, DRO, PID)", "compare_navs.csv", "v2_residual_robust", "Round 2", "95%", "v2_residual_robust"),
    ("Baseline: 12-1 momentum", "compare_navs.csv", "base_momentum_12_1", "Baseline", "95%", "base_momentum_12_1"),
    ("Baseline: QQQ + regime bands", "compare_navs.csv", "base_regime_qqq", "Baseline", "95%", "base_regime_qqq"),
    ("v3 ML, fully invested + trend", "risk_tiers/navs.csv", "v3_alpha_trend", "Round 3", "100%", "v3_alpha_trend"),
    ("v3 at 1.3x margin", "risk_tiers/navs.csv", "v3_alpha_trend_lev130", "Round 3", "130%", "v3_alpha_trend_lev130"),
    ("v3, hindsight-free universe", "v3_final/navs.csv", "K = I on pre-2015 universe", "Round 3 check", "100%", ""),
    ("v4 risk tier 1 (2x ETFs)", "risk_tiers/navs.csv", "v4_risk1_130", "Round 4", "130%", "v4_risk1_130"),
    ("v4 risk tier 2 (3x ETFs)", "risk_tiers/navs.csv", "v4_risk2_220", "Round 4", "220%", "v4_risk2_220"),
    ("v4 risk tier 3 (all 3x)", "risk_tiers/navs.csv", "v4_risk3_300", "Round 4", "300%", "v4_risk3_300"),
    ("v5 meta-Kelly + shift damping", "v5_eval/navs.csv", "M2 meta Kelly + shift damping (plan v5)", "Round 5",
     "100%", "v5_meta_kelly_shift"),
    ("v5 deep + LightGBM ensemble", "deep_eval/navs.csv", "D1 v3 structure, deep+LGBM online ensemble", "Round 5",
     "100%", "v5_deep_ens_100"),
    ("v5 deep only", "deep_eval/navs.csv", "D2 v3 structure, deep only", "Round 5", "100%", "v5_deep_100"),
    ("v5 deep ensemble 130%", "deep_eval/navs.csv", "D3 risk1 structure (130%), deep ensemble", "Round 5", "130%",
     "v5_deep_ens_130"),
    ("v5 deep ensemble 220%", "deep_eval/navs.csv", "D4 risk2 structure (220%), deep ensemble", "Round 5", "220%",
     "v5_deep_ens_220"),
    ("QQQ (Nasdaq-100)", "risk_tiers/navs.csv", "QQQ", "Benchmark", "100%", ""),
    ("SPY (S&P 500)", "risk_tiers/navs.csv", "SPY", "Benchmark", "100%", ""),
    ("60/40 SPY/IEF", "risk_tiers/navs.csv", "60/40", "Benchmark", "100%", ""),
    ("TQQQ buy & hold", "risk_tiers/navs.csv", "TQQQ (3x buy&hold)", "Benchmark", "300%", ""),
]


def build() -> pd.DataFrame:
    md = load_market_data(max_age_h=48)
    rows = []
    for label, f, col, fam, gross, reg in SOURCES:
        nav = pd.read_csv(REPORTS_DIR / f, index_col=0, parse_dates=True)[col].dropna()
        rf = md.bonds.close["SHY"].pct_change().reindex(nav.index)
        p = perf(nav, rf)
        a, b = perf(nav.loc[:"2020-12-31"], rf), perf(nav.loc["2021-01-01":], rf)
        y = nav.resample("YE").last()
        yr = y.pct_change()
        dd = lambda s, e: float((nav.loc[s:e] / nav.loc[s:e].cummax() - 1).min())
        rows.append({"Strategy": label, "Registered as": reg, "Family": fam, "Max gross": gross,
                     "CAGR": p["cagr"], "Vol": p["vol"], "Sharpe": p["sharpe"], "Max DD": p["max_drawdown"],
                     "Calmar": p["calmar"], "CAGR 16-20": a["cagr"], "CAGR 21-26": b["cagr"],
                     "Sharpe 21-26": b["sharpe"], "2022": float(yr.get(pd.Timestamp("2022-12-31"), float("nan"))),
                     "COVID DD": dd("2020-02-01", "2020-04-30"), "$100k ->": nav.iloc[-1] / nav.iloc[0] * 1e5})
    return pd.DataFrame(rows)


def to_markdown(t: pd.DataFrame) -> str:
    pct = ["CAGR", "Vol", "Max DD", "CAGR 16-20", "CAGR 21-26", "2022", "COVID DD"]
    cols = ["Strategy", "Max gross", "CAGR", "Sharpe", "Max DD", "Calmar", "CAGR 16-20", "CAGR 21-26",
            "Sharpe 21-26", "2022", "COVID DD", "$100k ->"]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in t.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if c in pct:
                cells.append(f"{v*100:.1f}%")
            elif c in ("Sharpe", "Calmar", "Sharpe 21-26"):
                cells.append(f"{v:.2f}")
            elif c == "$100k ->":
                cells.append(f"${v/1e6:.2f}M" if v >= 1e6 else f"${v/1e3:.0f}k")
            elif c == "Strategy" and r["Registered as"]:
                cells.append(f"{v} (`{r['Registered as']}`)")
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


if __name__ == "__main__":
    t = build()
    t.to_csv(REPORTS_DIR / "summary_table.csv", index=False)
    print(to_markdown(t))
