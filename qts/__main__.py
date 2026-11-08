"""CLI:  python -m qts backtest [--start 2016-01-04] | python -m qts paper run | python -m qts regime"""
from __future__ import annotations

import argparse


def main():
    ap = argparse.ArgumentParser(prog="qts")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("backtest", help="walk-forward backtest -> reports/BACKTEST.md")
    b.add_argument("--start", default="2016-01-04")
    b.add_argument("--end", default=None)
    p = sub.add_parser("paper", help="forward paper trading")
    p.add_argument("action", choices=["run"])
    p.add_argument("--cache-hours", type=float, default=0.0, help="reuse cached data younger than this")
    sub.add_parser("regime", help="print today's regime diagnostics")
    a = ap.parse_args()
    if a.cmd == "backtest":
        from .backtest.run import run_backtest
        run_backtest(a.start, a.end)
    elif a.cmd == "paper":
        from .paper.runner import run
        run(max_age_h=a.cache_hours)
    elif a.cmd == "regime":
        from .data.store import load_market_data
        from .regime.engine import classify, regime_signals
        r = classify(regime_signals(load_market_data(max_age_h=6)))
        print(r.tail(10)[["vix", "term", "spy_200", "credit21", "cp_prob", "maha", "regime", "why"]].to_string())


if __name__ == "__main__":
    main()
