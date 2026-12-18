"""Data behind the dashboard's comparison tabs (no Streamlit here, so it can be tested).

* Paper accounts can come from two places: this PC's own accounts (`<data folder>/paper`, written by the
  autopilot) and the GitHub bot's accounts in the repository checkout (`<repo>/paper`, updated by the daily
  Actions job, refreshed with `git pull`). The two are separate simulations of the same strategies.
* Forward research records (`paper/forward/<name>/` from the Actions job `forward-records`, or
  `<data folder>/forward/<name>/` from local runs) hold the signal records and the books recomputed from them.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ..config import PAPER_DIR, ROOT

REPO = Path(__file__).resolve().parents[2]
FORWARD = {"putwrite_vrp": "Put writing (VRP > 2)", "macro_stack": "Leading-indicator stacker"}


def paper_sources() -> dict[str, Path]:
    """Folders that hold paper accounts, labelled for the dashboard."""
    out = {"This PC (your autopilot)": PAPER_DIR}
    repo = REPO / "paper"
    if repo.exists() and repo.resolve() != PAPER_DIR.resolve():
        out["GitHub bot (repository, git pull to update)"] = repo
    return {k: v for k, v in out.items() if v.exists()}


def forward_sources() -> dict[str, Path]:
    out = {}
    repo = REPO / "paper" / "forward"
    if repo.exists():
        out["GitHub Actions (repository, git pull to update)"] = repo
    local = ROOT / "forward"
    if local.exists() and local.resolve() != repo.resolve():
        out["This PC"] = local
    home = Path.home() / "QTS" / "forward"
    if home.exists() and home.resolve() not in {p.resolve() for p in out.values()}:
        out["This PC (~/QTS)"] = home
    return out


def accounts(paper_dir: Path) -> list[str]:
    return sorted(d.name for d in paper_dir.iterdir() if (d / "state.json").exists()) if paper_dir.exists() else []


def load_navs(paper_dir: Path, names: list[str], fee_rate: float = 0.0) -> pd.DataFrame:
    """NAV per account (columns) by date; with fee_rate > 0 the commission is deducted from every trade."""
    from ..fees import after_fees
    cols = {}
    for n in names:
        p = paper_dir / n / "ledger.csv"
        if not p.exists():
            continue
        led = pd.read_csv(p, parse_dates=["date"]).drop_duplicates("date", keep="last").set_index("date")
        nav = led["nav"].astype(float)
        if fee_rate > 0:
            tp = paper_dir / n / "trades.csv"
            nav = after_fees(nav, pd.read_csv(tp) if tp.exists() else None, fee_rate)
        cols[n] = nav
    return pd.DataFrame(cols).sort_index()


def rebase(navs: pd.DataFrame, start: pd.Timestamp | None = None) -> pd.DataFrame:
    """Growth of 1: each column from its own first value, or all from `start` (columns without data then dropped)."""
    if start is None:
        return navs.apply(lambda s: s / s.dropna().iloc[0] if s.notna().any() else s)
    x = navs.loc[navs.index >= start]
    x = x.loc[:, x.iloc[0].notna()] if len(x) else x
    return x / x.iloc[0] if len(x) else x


def stats_table(navs: pd.DataFrame, bench: pd.Series | None = None, rf_annual: float = 0.04,
                start: pd.Timestamp | None = None) -> pd.DataFrame:
    """Per account over its own period (or from `start`): return, the benchmark over the same days, excess,
    annualised vol, Sharpe (needs 20 days), max drawdown."""
    rows = []
    for c in navs:
        v = navs[c].dropna()
        if start is not None:
            v = v.loc[v.index >= start]
        if len(v) < 2:
            continue
        x = v.pct_change().dropna()
        r = dict(account=c, since=v.index[0].date(), days=len(v), ret=v.iloc[-1] / v.iloc[0] - 1,
                 vol=x.std() * np.sqrt(252) if len(x) > 1 else np.nan,
                 sharpe=((x.mean() - rf_annual / 252) / x.std() * np.sqrt(252)) if len(x) >= 20 and x.std() > 0
                 else np.nan, mdd=(v / v.cummax() - 1).min())
        if bench is not None and len(bench):
            b = bench.reindex(bench.index.union(v.index)).ffill().reindex(v.index)
            if b.notna().all():
                r["bench"] = b.iloc[-1] / b.iloc[0] - 1
                r["excess"] = r["ret"] - r["bench"]
        rows.append(r)
    out = pd.DataFrame(rows)
    return out.sort_values("ret", ascending=False).reset_index(drop=True) if len(out) else out


def read_forward(folder: Path) -> dict:
    """Files of one forward record folder (missing ones are None)."""
    def rd(name, **kw):
        p = folder / name
        return pd.read_csv(p, **kw) if p.exists() else None
    rep = folder / "REPORT.md"
    return dict(signals=rd("signals.csv", parse_dates=["date"]), books=rd("books.csv", parse_dates=["date"]),
                targets=rd("targets.csv", parse_dates=["date"]),
                report=rep.read_text(encoding="utf-8") if rep.exists() else None)
