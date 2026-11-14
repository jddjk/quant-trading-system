"""Key curves for reports/MACRO_LETF.md:  python -m qts.macro_letf.report"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import SLEEVES, build
from .research import backtest, macro_features, macro_regime, macro_rule, stats


def curves():
    d = build()
    px = d["px"]
    reg = macro_regime(macro_features(d["macro"], px))
    prod = d["prod"].rename(columns={s.name: s.product for s in SLEEVES})
    und = d["und"].rename(columns={s.name: s.product for s in SLEEVES})
    cash, rf = d["cash"], d["rf"]
    dates = prod.index[prod.index >= "2006-01-03"]
    vol = np.log(prod).diff().rolling(20, min_periods=15).std() * np.sqrt(252)
    up = und > und.rolling(200, min_periods=150).mean()
    m21 = und / und.shift(21) - 1

    def mt(macro_on=True):
        def fn(dd, w):
            q = reg.get(dd)
            full = min(1.0, 0.45 / max(float(vol.at[dd, "TQQQ"]), 0.05))
            E = full if up.at[dd, "TQQQ"] else (0.5 * full if macro_on and q in ("deflation", "goldilocks")
                                                 and m21.at[dd, "TQQQ"] > 0 else 0.0)
            if macro_on and q == "stagflation":
                E *= 0.5
            tgt = {"TQQQ": E} if E > 0 else {}
            if macro_on and E < 0.5 * full:
                if q == "deflation" and up.at[dd, "TMF"]:
                    tgt["TMF"] = min(0.5, 0.45 / max(float(vol.at[dd, "TMF"]), 0.05))
                if q == "stagflation" and up.at[dd, "UGL"]:
                    tgt["UGL"] = min(0.5, 0.45 / max(float(vol.at[dd, "UGL"]), 0.05))
            cur = {a: float(x) for a, x in w.items() if x > 1e-6}
            out = {a: (cur.get(a, 0.0) if abs(tgt.get(a, 0.0) - cur.get(a, 0.0)) < 0.1 and tgt.get(a, 0) > 0
                       else tgt.get(a, 0.0)) for a in set(tgt) | set(cur)}
            s = sum(out.values())
            return {a: x / s for a, x in out.items()} if s > 1 else out
        return fn
    qqq = pd.DataFrame({"QQQ": d["und"]["nasdaq100"]})
    navs = {
        "macro_trend_tqqq (final)": backtest(mt(True), prod, cash, dates)["nav"],
        "TQQQ trend + vol 45% (no macro)": backtest(mt(False), prod, cash, dates)["nav"],
        "Macro quadrant rule (early only)": backtest(macro_rule(reg), prod, cash, dates)["nav"],
        "Buy & hold TQQQ": backtest(lambda dd, w: {"TQQQ": 1.0}, prod, cash, dates)["nav"],
        "QQQ (1x)": backtest(lambda dd, w: {"QQQ": 1.0}, qqq, cash, dates, fee=0.0)["nav"],
    }
    return pd.DataFrame(navs), rf


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    navs, rf = curves()
    navs.to_csv("reports/macro_letf/key_navs.csv")
    y = navs.resample("YE").last().pct_change()
    y.iloc[0] = navs.resample("YE").last().iloc[0] / navs.iloc[0] - 1
    y.index = y.index.year
    (y.T * 100).round(1).to_csv("reports/macro_letf/key_yearly.csv")
    print((y.T * 100).round(0).to_string())
    for c in navs:
        print(c, {k: round(v, 3) for k, v in stats(navs[c], rf).items()})
    fig, ax = plt.subplots(figsize=(11, 5.5))
    for c in navs:
        ax.plot(navs.index, navs[c], label=c, lw=2.2 if "final" in c else 1.2)
    ax.set_yscale("log")
    ax.set_title("Leveraged-ETF strategies, 2006-2026 (rebuilt histories, 0.3% cost per trade)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("reports/macro_letf/equity.png", dpi=110)
