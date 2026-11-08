"""Markdown + PNG reports (backtest and paper trading)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SERIES = {"Strategy": "#2a78d6", "SPY": "#eb6834", "QQQ": "#1baf7a", "60/40": "#eda100", "EW universe": "#e87ba4"}
INK, INK2, MUTED, GRID, BASE, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
REGIME_FILL = {"transition": ("#fab219", 0.14), "shock": ("#d03b3b", 0.14)}


def _style(ax):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(BASE)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def _shade(ax, regime: pd.Series):
    if regime is None or regime.empty:
        return
    blk = (regime != regime.shift()).cumsum()
    for _, seg in regime.groupby(blk):
        r = seg.iloc[0]
        if r in REGIME_FILL:
            c, a = REGIME_FILL[r]
            ax.axvspan(seg.index[0], seg.index[-1], color=c, alpha=a, lw=0)


def equity_chart(navs: pd.DataFrame, regime: pd.Series, path: Path, title: str, log=True):
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(11, 7.5), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.3]),
                                  facecolor=SURF)
    _style(ax), _style(ax2)
    _shade(ax, regime)
    ends = []
    bench = {"SPY", "QQQ", "60/40", "EW universe"}
    strats = [k for k in navs.columns if k not in bench]
    multi = len(strats) > 1
    for k in navs.columns:
        s = navs[k].dropna()
        is_b = k in bench
        ax.plot(s.index, s.values, color=SERIES.get(k, INK2),
                lw=(1.3 if is_b else 2.0) if multi else (2.4 if k == "Strategy" else 1.6),
                ls="--" if (multi and is_b) else "-", label=k + (" (benchmark)" if multi and is_b else ""),
                zorder=2 if is_b else 3)
        ends.append((s.iloc[-1], k))
    if log:
        ax.set_yscale("log")
    # direct labels at the right edge, de-collided
    ends.sort()
    ys = []
    for v, k in ends:
        y = np.log(v) if log else v
        ys.append([y, k, v])
    gap = (max(y for y, *_ in ys) - min(y for y, *_ in ys) + 1e-9) * 0.06
    for i in range(1, len(ys)):
        ys[i][0] = max(ys[i][0], ys[i - 1][0] + gap)
    for y, k, v in ys:
        yy = np.exp(y) if log else y
        ax.annotate(f"{k}  {v:.2f}x", xy=(navs.index[-1], yy), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK2)
    ax.set_title(title, loc="left", color=INK, fontsize=13, pad=10)
    ax.set_ylabel("Growth of $1" + (" (log)" if log else ""), color=INK2, fontsize=10)
    handles, labels = ax.get_legend_handles_labels()
    import matplotlib.patches as mp
    if regime is not None:
        handles += [mp.Patch(color=c, alpha=a * 2.5, label=f"{r} regime") for r, (c, a) in REGIME_FILL.items()]
    ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=9, ncol=4, labelcolor=INK2)
    for k in (strats + ["SPY"]):
        if k in navs:
            dd = navs[k] / navs[k].cummax() - 1
            ax2.plot(dd.index, dd.values * 100, color=SERIES.get(k, INK2), lw=1.4 if k == "SPY" else 1.8,
                     ls="--" if (multi and k == "SPY") else "-", label=k)
    ax2.set_ylabel("Drawdown %", color=INK2, fontsize=10)
    ax2.axhline(0, color=BASE, lw=1)
    ax2.legend(loc="lower left", frameon=False, fontsize=8, labelcolor=INK2, ncol=3 if multi else 1)
    fig.subplots_adjust(right=0.84, hspace=0.08, left=0.08, top=0.93, bottom=0.06)
    fig.savefig(path, dpi=110, facecolor=SURF)
    plt.close(fig)


def decile_chart(mono: pd.Series, path: Path):
    fig, ax = plt.subplots(figsize=(7.5, 3.6), facecolor=SURF)
    _style(ax)
    vals = mono.values * 100
    ax.bar(np.arange(1, len(vals) + 1), vals, color="#2a78d6", width=0.72, edgecolor=SURF, lw=2)
    for i, v in enumerate(vals, 1):
        ax.annotate(f"{v:+.2f}", (i, v), xytext=(0, 3 if v >= 0 else -11), textcoords="offset points",
                    ha="center", fontsize=8, color=INK2)
    ax.axhline(0, color=BASE, lw=1)
    ax.set_xticks(range(1, len(vals) + 1))
    ax.set_xlabel("Predicted decile (1 = worst expected, 10 = best)", color=INK2, fontsize=9)
    ax.set_ylabel("Realised 20d excess return %", color=INK2, fontsize=9)
    ax.set_title("Out-of-sample decile monotonicity", loc="left", color=INK, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110, facecolor=SURF)
    plt.close(fig)


def fmt_stats(stats: pd.DataFrame) -> str:
    cols = ["total_return", "cagr", "vol", "sharpe", "sortino", "max_drawdown", "calmar"]
    pct = {"total_return", "cagr", "vol", "max_drawdown"}
    head = "| | " + " | ".join(c.replace("_", " ").title() for c in cols) + " |"
    sep = "|---" * (len(cols) + 1) + "|"
    rows = []
    for k, r in stats.iterrows():
        cells = [f"{r[c]*100:.1f}%" if c in pct else f"{r[c]:.2f}" for c in cols]
        name = f"**{k}**" if k == "Strategy" else k
        rows.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join([head, sep, *rows])


def write_backtest_report(res: dict, out_dir: Path):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    led, navs, stats, ex = res["ledger"], res["navs"], res["stats"], res["extra"]
    equity_chart(navs, led["regime"], out_dir / "backtest_equity.png",
                 f"Walk-forward backtest {navs.index[0].date()} to {navs.index[-1].date()} (net of costs)")
    decile_chart(res["mono"], out_dir / "backtest_deciles.png")
    ic = res["ic"]
    ic_year = ic.groupby(ic.index.year).mean()
    s, b = stats.loc["Strategy"], stats
    gate = lambda ok: "PASS" if ok else "FAIL"
    gates = [
        ("Sharpe > SPY, QQQ, 60/40", s.sharpe > b.loc[["SPY", "QQQ", "60/40"], "sharpe"].max()),
        ("Calmar > SPY, QQQ, 60/40", s.calmar > b.loc[["SPY", "QQQ", "60/40"], "calmar"].max()),
        ("Max drawdown shallower than SPY and QQQ", s.max_drawdown > max(b.loc["SPY", "max_drawdown"], b.loc["QQQ", "max_drawdown"])),
        ("CAGR > equal-weight universe (skill beyond universe choice)", s.cagr > b.loc["EW universe", "cagr"]),
        ("Mean OOS IC > 0 with t > 2", ex["ic_mean"] > 0 and ex["ic_t"] > 2),
        ("Top decile > bottom decile", res["mono"].iloc[-1] > res["mono"].iloc[0]),
    ]
    md = f"""# Backtest report

_Walk-forward, purged + embargoed, retrained every {63} trading days; weekly rebalancing;
decisions at close, fills at next open; spread + square-root impact costs; dividends reinvested._

![equity](backtest_equity.png)

## Performance (net of costs)

{fmt_stats(stats)}

* Annual turnover: **{ex['annual_turnover']:.1f}x** NAV, cost drag: **{ex['cost_drag_pa']*100:.2f}% / yr**
* Time in regimes: {", ".join(f"{k} {v*100:.0f}%" for k, v in ex['regime_share'].items())}
* ACI 80%-interval realised coverage: {ex['aci_coverage']*100:.1f}%

## Signal quality (out of sample)

* Mean rank IC: **{ex['ic_mean']:.4f}** (t-stat with overlap correction: {ex['ic_t']:.2f})
* IC by year: {", ".join(f"{y}: {v:+.3f}" for y, v in ic_year.items())}

![deciles](backtest_deciles.png)

## Stage-gate checks

| Gate | Result |
|---|---|
""" + "\n".join(f"| {g} | {gate(ok)} |" for g, ok in gates) + """

## Caveats (read before trusting the numbers)

1. **Hindsight universe.** The ticker list was chosen in 2026; it includes stocks that became famous
   winners. This inflates *both* the strategy and the "EW universe" benchmark. The comparison that
   measures model skill is **Strategy vs EW universe**, not Strategy vs SPY.
2. Hyper-parameters were fixed a priori, but the designer (and the model family) was chosen knowing
   2016-2026 market history; expect live results to be worse than the backtest.
3. Costs assume a zero-commission broker and liquid large caps at small size.
4. **Post-hoc changes (data snooping disclosure).** Three changes were made after looking at
   backtest output: (a) turnover aversion in the optimizer, (b) averaging the last 4 weekly forecasts
   (turnover fell from ~35x to ~18x per year), (c) a regime-dependent portfolio beta cap after the first
   full run showed high-beta concentration in 2022 (Sharpe 0.80 -> 0.90, max DD -31.9% -> -28.8%).
   Part of that improvement is in-sample.
5. The only unbiased test is the **forward paper-trading ledger** in `paper/`.
"""
    (out_dir / "BACKTEST.md").write_text(md)
    stats.to_csv(out_dir / "backtest_stats.csv")
    led.to_csv(out_dir / "backtest_ledger.csv")
    print(stats.round(3).to_string())
    print({k: v for k, v in ex.items() if k != "regime_share"})
