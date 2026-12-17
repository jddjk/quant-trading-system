"""Summarize one validation run and compare it with the previous one (stdlib only).

Writes <run-dir>/SUMMARY.md, copies it to <state>/LATEST.md and appends to <state>/history.csv.
Called by backtest_loop.ps1; can be re-run by hand on any run folder.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
from pathlib import Path

BENCH = {"SPY", "QQQ", "IEF", "60/40", "60-40", "EW universe"}


def read_stats(run_dir: Path) -> dict[str, dict[str, float]]:
    f = run_dir / "compare_stats.csv"
    if not f.exists():
        return {}
    out = {}
    with f.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            name = row.pop("") if "" in row else row.pop(next(iter(row)))
            vals = {}
            for k, v in row.items():
                try:
                    vals[k] = float(v)
                except (TypeError, ValueError):
                    pass
            out[name] = vals
    return out


def tests_line(run_dir: Path) -> str:
    f = run_dir / "tests.log"
    if not f.exists():
        return "skipped"
    lines = [l.strip() for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    for l in reversed(lines):
        if re.search(r"\b(passed|failed|error|errors|no tests ran)\b", l):
            return l.strip("= ")
    return lines[-1] if lines else "no output"


def pct(x):
    return "" if x is None else f"{x * 100:.1f}%"


def num(x):
    return "" if x is None else f"{x:.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--runs-root", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--sha", default="")
    ap.add_argument("--ref", default="")
    ap.add_argument("--tests-code", type=int, default=-1)
    ap.add_argument("--backtest-code", type=int, default=-1)
    ap.add_argument("--sharpe-drop", type=float, default=0.10)
    ap.add_argument("--maxdd-worse", type=float, default=0.05)
    a = ap.parse_args()

    run_dir, state = Path(a.run_dir), Path(a.state)
    cur = read_stats(run_dir)
    prev_dir = None
    for d in sorted(Path(a.runs_root).iterdir(), reverse=True):
        if d.is_dir() and d.name < run_dir.name and (d / "compare_stats.csv").exists():
            prev_dir = d
            break
    prev = read_stats(prev_dir) if prev_dir else {}

    tests = "skipped" if a.tests_code == -1 else tests_line(run_dir)
    tests_ok = a.tests_code in (0, -1)
    bt_ok = a.backtest_code == 0 and bool(cur)
    regressions, rows = [], []
    for name, s in cur.items():
        p = prev.get(name, {})
        sh, psh = s.get("sharpe"), p.get("sharpe")
        dd, pdd = s.get("max_drawdown"), p.get("max_drawdown")
        d_sh = None if sh is None or psh is None else sh - psh
        flag = ""
        if name not in BENCH:
            if d_sh is not None and d_sh < -a.sharpe_drop:
                flag = "Sharpe down"
            if dd is not None and pdd is not None and abs(dd) - abs(pdd) > a.maxdd_worse:
                flag = (flag + ", " if flag else "") + "drawdown worse"
            if flag:
                regressions.append(f"{name}: {flag}")
        rows.append((name, s, d_sh, flag))

    verdict = "PASS"
    if not tests_ok or not bt_ok:
        verdict = "FAIL"
    elif regressions:
        verdict = "REGRESSION"
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [f"# Local validation: {verdict}", "",
          f"{now} | ref `{a.ref}` @ `{a.sha[:7]}` | tests: {tests} | backtest exit code {a.backtest_code}", "",
          f"Compared with: `{prev_dir.name}`" if prev_dir else "Compared with: (first run)", ""]
    if regressions:
        md += ["**Regressions** (Sharpe drop > %.2f or max drawdown worse by > %.0f pp):" % (a.sharpe_drop, a.maxdd_worse * 100), ""]
        md += [f"- {r}" for r in regressions] + [""]
    if rows:
        md += ["| Strategy | CAGR | Sharpe | vs prev | Max DD | Calmar | Flag |", "|---|---|---|---|---|---|---|"]
        for name, s, d_sh, flag in sorted(rows, key=lambda r: -(r[1].get("sharpe") or -9)):
            md.append(f"| {name} | {pct(s.get('cagr'))} | {num(s.get('sharpe'))} | "
                      f"{'' if d_sh is None else f'{d_sh:+.2f}'} | {pct(s.get('max_drawdown'))} | "
                      f"{num(s.get('calmar'))} | {flag} |")
    else:
        md += ["No backtest results: see compare.err.log in the run folder."]
    md += ["", f"Run folder: `{run_dir}`",
           "Sharpe moves of up to ~0.1 also come from vendor data revisions; treat smaller differences as noise."]
    text = "\n".join(md) + "\n"
    (run_dir / "SUMMARY.md").write_text(text, encoding="utf-8")
    (state / "LATEST.md").write_text(text, encoding="utf-8")

    hist = state / "history.csv"
    new = not hist.exists()
    with hist.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["run", "time", "ref", "sha", "verdict", "tests_code", "backtest_code",
                        "strategy", "cagr", "sharpe", "max_drawdown", "calmar"])
        for name, s, _, _ in rows or [("", {}, None, "")]:
            w.writerow([run_dir.name, now, a.ref, a.sha[:7], verdict, a.tests_code, a.backtest_code, name,
                        s.get("cagr", ""), s.get("sharpe", ""), s.get("max_drawdown", ""), s.get("calmar", "")])
    print(text)


if __name__ == "__main__":
    main()
