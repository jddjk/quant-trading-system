"""Charts for reports/DIAGNOSTICS.md, built from the CSVs written by run_diagnostics / evaluate."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from ..backtest.report import BASE, GRID, INK, INK2, MUTED, SURF, _style  # noqa: E402

POS, NEG, TOT = "#2a78d6", "#eb6834", "#52514e"


def waterfall(att_csvs: dict[str, Path], path: Path):
    fig, axes = plt.subplots(1, len(att_csvs), figsize=(6.2 * len(att_csvs), 4.2), facecolor=SURF, sharey=True)
    axes = np.atleast_1d(axes)
    for ax, (name, f) in zip(axes, att_csvs.items()):
        _style(ax)
        a = pd.read_csv(f, index_col=0).loc["ALL"] * 100
        steps = [("QQQ", a["bench"], "total"), ("stock\nselection", a["selection"], "d"),
                 ("exposure\n(timing/cash)", a["exposure"], "d"), ("bond\nsleeve", a["bonds"], "d"),
                 ("trading\ncosts", a["costs"], "d"), ("other", a["residual"], "d"), (name, a["strategy"], "total")]
        run = 0.0
        for i, (lab, v, kind) in enumerate(steps):
            if kind == "total":
                ax.bar(i, v, color=TOT, width=0.62, edgecolor=SURF, lw=2)
                run = v
                y = v
            else:
                bottom = run if v >= 0 else run + v
                ax.bar(i, abs(v), bottom=bottom, color=POS if v >= 0 else NEG, width=0.62, edgecolor=SURF, lw=2)
                run += v
                y = run if v >= 0 else bottom
            ax.annotate(f"{v:+.1f}" if kind != "total" else f"{v:.1f}%", (i, max(y, run) if v >= 0 else y),
                        xytext=(0, 3 if v >= 0 else -12), textcoords="offset points", ha="center", fontsize=9, color=INK2)
        ax.set_xticks(range(len(steps)))
        ax.set_xticklabels([s[0] for s in steps], fontsize=8, color=INK2)
        ax.axhline(0, color=BASE, lw=1)
        ax.set_title(f"{name}: annual return vs QQQ, 2016-2026", loc="left", fontsize=11, color=INK)
    axes[0].set_ylabel("% per year", color=INK2)
    fig.tight_layout()
    fig.savefig(path, dpi=110, facecolor=SURF)
    plt.close(fig)


def spells_chart(spells_csv: Path, path: Path, name="v2"):
    s = pd.read_csv(spells_csv, parse_dates=["start"])
    fig, ax = plt.subplots(figsize=(11, 3.8), facecolor=SURF)
    _style(ax)
    v = s["benefit"] * 100
    colors = [POS if x >= 0 else NEG for x in v]
    hatch = ["//" if k == "shock" else "" for k in s["kind"]]
    bars = ax.bar(s["start"], v, width=12, color=colors, edgecolor=SURF, lw=0.5)
    for b, h in zip(bars, hatch):
        b.set_hatch(h)
    ax.axhline(0, color=BASE, lw=1)
    ax.set_ylabel("benefit vs staying invested (pp)", color=INK2, fontsize=9)
    helped = (v > 0).sum()
    ax.set_title(f"{name}: effect of each defensive regime spell (spell + 20 days). Helped {helped} of {len(v)}; "
                 f"total {v.sum():+.0f} pp", loc="left", fontsize=11, color=INK)
    import matplotlib.patches as mp
    ax.legend(handles=[mp.Patch(color=POS, label="de-risking helped"), mp.Patch(color=NEG, label="de-risking hurt"),
                       mp.Patch(facecolor="white", edgecolor=INK2, hatch="//", label="shock spell (hatched)")],
              frameon=False, fontsize=8, loc="lower left", labelcolor=INK2)
    fig.tight_layout()
    fig.savefig(path, dpi=110, facecolor=SURF)
    plt.close(fig)


if __name__ == "__main__":
    d = Path("reports/diagnostics")
    waterfall({"v1": d / "attribution_v1.csv", "v2": d / "attribution_v2.csv"}, d / "waterfall.png")
    spells_chart(d / "regime_spells_v2.csv", d / "spells_v2.png")
    print("charts written")
