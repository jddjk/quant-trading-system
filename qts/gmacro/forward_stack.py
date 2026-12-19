"""Forward (out-of-sample) record of the leading-indicator macro stacker. Records signals only and places no orders.

    python -m qts.gmacro.forward_stack [--dir DIR]

The hypothesis comes from reports/gmacro/GMACRO.md, section 4 (group ablation): among the macro signal groups,
only the leading indicators kept their predictive power in 2017-26 (IC +0.10). The stacker in that study
combined the learners by their past ICIR, tilted inverse-volatility weights by its score (tilt 1), and held
each portfolio for 60 trading days. The study chose that rule after seeing 2017-26, so only data that arrives
from now on can confirm or refute it.

Each trading day this module appends the target weights of three books to `targets.csv`, computed on that
day's close. Rows already in the file are never rewritten.

* `leading`: the stacker that uses only the 12 leading-indicator signals.
* `all signals`: the same stacker on all 95 macro signals (the comparison the hypothesis is about).
* `risk parity`: the inverse-volatility base both stackers tilt.

From those frozen records, `books.csv` and `REPORT.md` simulate each book on the asset open prices
(`qts.research.sim.simulate`: fills at the next open, 0.28% cost per unit traded). Each book trades every
60 trading days from the first record, using the latest targets recorded on or before that day. 60/40 SPY/IEF
and SPY are simulated alongside, on the same schedule. `signals.csv` keeps the leading-indicator z-scores
and the learner weights for each day.

The daily GitHub Actions job `forward-records` runs this into paper/forward/macro_stack/. Local runs default to
~/QTS/forward/macro_stack.
"""
from __future__ import annotations

import argparse
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

H = 60
GROUP = "leading"
BOOKS = ["leading", "all signals", "risk parity"]
DEFAULT_DIR = Path.home() / "QTS" / "forward" / "macro_stack"
MIN_LEAD_COVERAGE = 0.75        # share of the leading signals that must have data at the recorded close
MIN_ALL_COVERAGE = 0.60         # share of all macro signals


# --------------------------------------------------------------------------------------------- today's targets
def stack_today(md, Z: pd.DataFrame, zmeta: pd.DataFrame, asg: dict) -> tuple[pd.Timestamp, dict, dict]:
    """Target weights of each book at the latest close, and that day's leading-indicator diagnostics."""
    from . import learners as L
    from .portfolio import targets
    lead = list(zmeta.index[zmeta.group == GROUP])
    out, diag = {}, {}
    for book, feats in (("leading", lead), ("all signals", None)):
        g = L.make_grid(md, Z, asg, H, features=feats, anchor="end")
        fcs = L.learner_suite(g)
        comb, W, _ = L.meta(g, fcs, mode="icir")
        last = str(g.dates[-1].date())
        out[book] = targets(g, comb, every=1, tilt=1.0, live=last).iloc[-1]
        if book == "leading":
            out["risk parity"] = targets(g, None, every=1, live=last).iloc[-1]
            diag.update({f"w_{k}": float(v) for k, v in W.iloc[-1].items()})
            diag["score_top"] = ", ".join(f"{a} {s:+.2f}" for a, s in
                                          sorted(zip(g.assets, comb[-1]), key=lambda x: -x[1])[:5])
            diag["score_bottom"] = ", ".join(f"{a} {s:+.2f}" for a, s in
                                             sorted(zip(g.assets, comb[-1]), key=lambda x: x[1])[:5])
    date = g.dates[-1]
    diag.update({f: float(Z.at[date, f]) if pd.notna(Z.at[date, f]) else np.nan for f in lead})
    diag["cov_leading"] = float(Z.loc[date, lead].notna().mean())
    diag["cov_all"] = float(Z.loc[date].notna().mean())
    return date, out, diag


def quality_problems(diag: dict, date: pd.Timestamp, latest_close: pd.Timestamp | None) -> list[str]:
    """Reasons not to record today (empty = fine): missing macro data, or prices that stop before the latest close."""
    out = []
    if diag.get("cov_leading", 0.0) < MIN_LEAD_COVERAGE:
        miss = [k for k, v in diag.items() if not k.startswith(("w_", "cov_", "score_")) and pd.isna(v)]
        out.append(f"only {diag.get('cov_leading', 0):.0%} of the leading signals have data (missing: {', '.join(miss)})")
    if diag.get("cov_all", 0.0) < MIN_ALL_COVERAGE:
        out.append(f"only {diag.get('cov_all', 0):.0%} of all macro signals have data")
    if latest_close is not None and latest_close > date:
        out.append(f"asset prices end {date.date()} but the S&P 500 closed {latest_close.date()} (incomplete download)")
    return out


def valid_dates(sig: pd.DataFrame) -> set:
    """Recorded days whose macro data were complete enough (older rows without a coverage column are judged
    from their leading-indicator values). Rows written during a data outage stay in the file but are not used."""
    if sig is None or sig.empty:
        return set()
    if "cov_leading" in sig:
        cov = sig["cov_leading"]
    else:
        cov = pd.Series(np.nan, index=sig.index)
    feats = [c for c in sig.columns if c != "date" and not c.startswith(("w_", "cov_", "score_"))]
    est = sig[feats].notna().mean(axis=1) if feats else pd.Series(0.0, index=sig.index)
    cov = cov.fillna(est)
    return set(pd.to_datetime(sig.loc[cov >= MIN_LEAD_COVERAGE, "date"]))


# --------------------------------------------------------------------------------------------- ledger
def append_targets(path: Path, date: pd.Timestamp, weights: dict, now: pd.Timestamp | None = None) -> bool:
    """Append one row per book for `date` unless that date is already recorded. Returns True if added."""
    old = pd.read_csv(path, parse_dates=["date"]) if path.exists() else pd.DataFrame()
    if len(old) and (old["date"] >= date).any():
        return False
    stamp = (now or pd.Timestamp.now(tz="UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = pd.DataFrame([dict(date=date, book=b, recorded_at=stamp, **weights[b].to_dict()) for b in BOOKS])
    out = pd.concat([old, rows], ignore_index=True) if len(old) else rows
    lead = ["date", "book", "recorded_at"]
    out = out[lead + [c for c in out.columns if c not in lead]]
    out.to_csv(path, index=False, date_format="%Y-%m-%d", float_format="%.6f")
    return True


def append_signals(path: Path, date: pd.Timestamp, diag: dict) -> None:
    old = pd.read_csv(path, parse_dates=["date"]) if path.exists() else pd.DataFrame()
    if len(old) and (old["date"] >= date).any():
        return
    row = pd.DataFrame([dict(date=date, **diag)])
    out = pd.concat([old, row], ignore_index=True) if len(old) else row
    out.to_csv(path, index=False, date_format="%Y-%m-%d", float_format="%.4f")


# --------------------------------------------------------------------------------------------- books
def schedule(dates: pd.DatetimeIndex, first: pd.Timestamp, every: int = H) -> pd.DatetimeIndex:
    """Rebalance dates: the first recorded day, then every `every` trading days."""
    d = dates[dates >= first]
    return d[::every]


def next_trade(dates: pd.DatetimeIndex, first: pd.Timestamp, last: pd.Timestamp, every: int = H) -> int:
    """Trading days from `last` to the next scheduled trade (0 = `last` is a trade day)."""
    n = int(((dates >= first) & (dates <= last)).sum())
    return (-(n - 1)) % every


def book_targets(rec: pd.DataFrame, dates: pd.DatetimeIndex, assets: list) -> dict[str, pd.DataFrame]:
    """Targets on each rebalance date: the latest recorded on or before it (causal)."""
    rec = rec.sort_values("date")
    first = rec["date"].min()
    sch = schedule(dates, first)
    out = {}
    for b in BOOKS:
        r = rec[rec.book == b].set_index("date").reindex(columns=assets).fillna(0.0)
        if r.empty:
            continue
        t = r.reindex(r.index.union(sch)).ffill().reindex(sch).dropna(how="all")
        out[b] = t
    fixed = {"60/40 SPY/IEF": {"SPY": 0.6, "IEF": 0.4}, "SPY": {"SPY": 1.0}}
    for name, w in fixed.items():
        out[name] = pd.DataFrame([[w.get(a, 0.0) for a in assets]] * len(sch), index=sch, columns=assets)
    return out


def run_books(rec: pd.DataFrame, oo: pd.DataFrame, rf: pd.Series) -> pd.DataFrame:
    from ..research.sim import simulate
    assets = [c for c in rec.columns if c not in ("date", "book", "recorded_at")]
    tg = book_targets(rec, oo.index, assets)
    start = rec["date"].min()
    navs = {b: simulate(t, oo, rf, start=start)["nav"] for b, t in tg.items()}
    books = pd.DataFrame(navs)
    books.index.name = "date"
    return books


def book_stats(books: pd.DataFrame, rf: pd.Series) -> pd.DataFrame:
    rows = []
    for c in books:
        v = books[c].dropna()
        x = v.pct_change().dropna()
        r = dict(book=c, days=len(v), total_return=v.iloc[-1] / v.iloc[0] - 1,
                 max_drawdown=(v / v.cummax() - 1).min())
        if len(x) >= 60:
            ex = x - rf.reindex(x.index).fillna(0)
            r.update(sharpe=ex.mean() / ex.std() * np.sqrt(252), vol=x.std() * np.sqrt(252))
        rows.append(r)
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- report
def _f(x, f="{:.2f}"):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f.format(x)


def write_report(out: Path, rec: pd.DataFrame, sig: pd.DataFrame, books: pd.DataFrame, rf: pd.Series,
                 zmeta: pd.DataFrame | None, dates: pd.DatetimeIndex, excluded: list | None = None,
                 status: str = "") -> str:
    excl = ("Excluded (macro data missing when recorded): " + ", ".join(str(d.date()) for d in excluded) + ".\n"
            if excluded else "")
    if status:
        excl = f"Last run: {status}\n\n" + excl
    if rec.empty:
        text = ("# Forward record: leading-indicator macro stacker\n\nNo valid record yet. " + excl)
        (out / "REPORT.md").write_text(text, encoding="utf-8")
        return text
    last = rec["date"].max()
    first = rec["date"].min()
    assets = [c for c in rec.columns if c not in ("date", "book", "recorded_at")]
    cur = rec[rec.date == last].set_index("book")[assets].T
    cur = cur[(cur > 0.0005).any(axis=1)].sort_values("leading", ascending=False)
    k = next_trade(dates, first, last)
    when = "at this close (filled at the next open)" if k == 0 else f"in {k} trading day(s)"
    s = sig.iloc[-1] if len(sig) else pd.Series(dtype=float)
    L = [
        "# Forward record: leading-indicator macro stacker\n",
        "Signals only. No orders are placed. Generated by `python -m qts.gmacro.forward_stack` (daily GitHub Actions "
        "job `forward-records`). Hypothesis and method: reports/gmacro/GMACRO.md, section 4.\n",
        f"Recorded since **{first.date()}** ({rec['date'].nunique()} days). Latest close **{last.date()}**. "
        f"Books trade every {H} trading days from the first record; next trade {when}.\n",
        excl,
        "## Books since the start of the record\n",
        "| book | days | total return | max drawdown | Sharpe | vol |", "|---|---|---|---|---|---|",
    ]
    for _, r in book_stats(books, rf).iterrows():
        L.append(f"| {r.book} | {r.days} | {_f(r.total_return, '{:+.2%}')} | {_f(r.max_drawdown, '{:.2%}')} | "
                 f"{_f(r.get('sharpe', np.nan))} | {_f(r.get('vol', np.nan), '{:.1%}')} |")
    L += ["", "Sharpe and vol appear after 60 recorded days. A verdict needs several 60-day holding periods.\n",
          f"## Target weights at the {last.date()} close\n",
          "| asset | " + " | ".join(cur.columns) + " |", "|---|" + "---|" * len(cur.columns)]
    for a, r in cur.iterrows():
        L.append(f"| {a} | " + " | ".join(f"{v:.1%}" for v in r) + " |")
    if len(s):
        L += ["", f"Strongest leading-stacker scores: {s.get('score_top', '')}. Weakest: {s.get('score_bottom', '')}.\n",
              "## Leading indicators today (expanding z-score since 1990)\n", "| signal | z | meaning |", "|---|---|---|"]
        lead = [c for c in sig.columns if zmeta is not None and c in zmeta.index] if zmeta is not None else []
        for f in lead:
            L.append(f"| {f} | {_f(s.get(f), '{:+.2f}')} | {zmeta.at[f, 'description']} |")
        w = {c[2:]: s[c] for c in sig.columns if c.startswith("w_") and pd.notna(s.get(c))}
        if w:
            L += ["", "Learner weights in the leading stacker (past ICIR, 0 = switched off): "
                  + ", ".join(f"{k} {v:.0%}" for k, v in w.items()) + ".\n"]
    text = "\n".join(L) + "\n"
    (out / "REPORT.md").write_text(text, encoding="utf-8")
    return text


# --------------------------------------------------------------------------------------------- main
def refresh(out: Path, md, zmeta: pd.DataFrame | None = None, status: str = "") -> pd.DataFrame | None:
    """Rebuild books.csv and REPORT.md from the frozen records and the latest prices."""
    tp, sp = out / "targets.csv", out / "signals.csv"
    if not tp.exists():
        return None
    rec = pd.read_csv(tp, parse_dates=["date"])
    sig = pd.read_csv(sp, parse_dates=["date"]) if sp.exists() else pd.DataFrame()
    ok = valid_dates(sig)
    excluded = sorted(set(rec["date"]) - ok)
    rec, sig = rec[rec["date"].isin(ok)], sig[sig["date"].isin(ok)] if len(sig) else sig
    if rec.empty:
        write_report(out, rec, sig, pd.DataFrame(), md.rf, zmeta, md.dates, excluded, status)
        return None
    books = run_books(rec, md.open_returns(), md.rf)
    books.to_csv(out / "books.csv", date_format="%Y-%m-%d", float_format="%.6f")
    write_report(out, rec, sig, books, md.rf, zmeta, md.dates, excluded, status)
    return books


def main(argv=None):
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", default=str(DEFAULT_DIR), help="output folder (default ~/QTS/forward/macro_stack)")
    a = ap.parse_args(argv)
    from .data import build, market
    from .signals import asset_signals, macro_signals
    t0 = time.time()
    out = Path(a.dir)
    out.mkdir(parents=True, exist_ok=True)
    md = build()
    _, Z, zmeta = macro_signals(md)
    date, w, diag = stack_today(md, Z, zmeta, asset_signals(md))
    spx = market()["close"]["^SPX"]
    problems = quality_problems(diag, date, spx.last_valid_index())
    added = False
    if not problems:
        added = append_targets(out / "targets.csv", date, w)
        if added:
            append_signals(out / "signals.csv", date, diag)
    stamp = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")
    status = (f"{stamp}, close {date.date()}: " + ("NOT recorded: " + "; ".join(problems) if problems else
              f"{'recorded' if added else 'already recorded'} (macro data: leading {diag['cov_leading']:.0%}, "
              f"all {diag['cov_all']:.0%})"))
    refresh(out, md, zmeta, status)
    if problems:
        print(f"[forward_stack] {date.date()} NOT recorded: " + "; ".join(problems))
        raise SystemExit(1)                              # visible in the Actions run; tomorrow's run tries again
    top = w["leading"].sort_values(ascending=False).head(5)
    print(f"[forward_stack] {date.date()} {'recorded' if added else 'already recorded'} in {time.time() - t0:.0f}s "
          f"(leading data {diag['cov_leading']:.0%}, all {diag['cov_all']:.0%}); "
          f"leading stacker top: " + ", ".join(f"{k} {v:.1%}" for k, v in top.items()))


if __name__ == "__main__":
    main()
