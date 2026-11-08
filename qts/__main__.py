"""CLI entry point (also the packaged executable).

  qts                                   interactive menu
  qts strategies                        list registered strategies
  qts paper run [--strategy NAME ...]   update paper accounts (default: paper/ACTIVE)
  qts backtest --strategy NAME [--start 2016-01-04]
  qts compare [--strategies a,b,c] [--start 2016-01-04]
  qts regime                            today's regime diagnostics
  qts broker status|plan|sync ...       connect a paper account to a real broker (see docs/BROKERS.md)
"""
from __future__ import annotations

import argparse
import sys


def _strategies():
    from .strategies import registry
    for n in registry.names():
        s = registry.get(n)
        print(f"{n:24s} {s.fingerprint()}  {s.description}")


def _paper(names, cache_hours):
    from .paper.runner import run
    run(names or None, max_age_h=cache_hours)


def _backtest(strategy, start, end):
    from .backtest.run import run_backtest
    run_backtest(start, end, strategy=strategy)


def _compare(strats, start, end):
    from .backtest.run import compare
    from .strategies import registry
    compare(strats or registry.names(), start, end)


def _regime():
    from .data.store import load_market_data
    from .regime.engine import classify, regime_signals
    r = classify(regime_signals(load_market_data(max_age_h=6)))
    print(r.tail(10)[["vix", "term", "spy_200", "credit21", "cp_prob", "maha", "regime", "why"]].to_string())


def interactive():
    from .config import ROOT
    print(f"\nQTS quant trading system (simulation only)\nData folder: {ROOT}\n")
    menu = {
        "1": ("Update all paper accounts (run once per day after the US close)", lambda: _paper(None, 0)),
        "2": ("Show leaderboard", lambda: print((ROOT / "paper" / "LEADERBOARD.md").read_text()
                                                 if (ROOT / "paper" / "LEADERBOARD.md").exists() else "No accounts yet.")),
        "3": ("List strategies", _strategies),
        "4": ("Backtest one strategy", lambda: _backtest(input("strategy name: ").strip() or "v1_decile_lgbm",
                                                          input("start [2016-01-04]: ").strip() or "2016-01-04", None)),
        "5": ("Compare all strategies (backtest, ~5 min each)", lambda: _compare(None, "2016-01-04", None)),
        "6": ("Show today's market regime", _regime),
        "q": ("Quit", None),
    }
    while True:
        print()
        for k, (label, _) in menu.items():
            print(f"  {k}) {label}")
        c = input("> ").strip().lower()
        if c == "q" or c not in menu:
            if c == "q":
                return
            continue
        try:
            menu[c][1]()
        except Exception as e:
            print(f"error: {e}")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        return interactive()
    ap = argparse.ArgumentParser(prog="qts")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("strategies", help="list registered strategies")
    b = sub.add_parser("backtest", help="walk-forward backtest -> reports/<strategy>/")
    b.add_argument("--strategy", default="v1_decile_lgbm")
    b.add_argument("--start", default="2016-01-04")
    b.add_argument("--end", default=None)
    c = sub.add_parser("compare", help="backtest several strategies -> reports/COMPARE.md")
    c.add_argument("--strategies", default="", help="comma-separated (default: all)")
    c.add_argument("--start", default="2016-01-04")
    c.add_argument("--end", default=None)
    p = sub.add_parser("paper", help="forward paper trading")
    p.add_argument("action", choices=["run"])
    p.add_argument("--strategy", action="append", default=[], help="repeatable; default: paper/ACTIVE")
    p.add_argument("--cache-hours", type=float, default=0.0, help="reuse cached data younger than this")
    sub.add_parser("regime", help="print today's regime diagnostics")
    br = sub.add_parser("broker", help="mirror a paper strategy to a broker account (see docs/BROKERS.md)")
    br.add_argument("action", choices=["status", "plan", "sync"])
    br.add_argument("--strategy", default="v1_decile_lgbm")
    br.add_argument("--broker", default="alpaca")
    br.add_argument("--live", action="store_true", help="LIVE money (also requires QTS_ALLOW_LIVE=1)")
    br.add_argument("--execute", action="store_true", help="actually submit orders (default: dry run)")
    a = ap.parse_args(argv)
    if a.cmd == "strategies":
        _strategies()
    elif a.cmd == "backtest":
        _backtest(a.strategy, a.start, a.end)
    elif a.cmd == "compare":
        _compare([s for s in a.strategies.split(",") if s], a.start, a.end)
    elif a.cmd == "paper":
        _paper(a.strategy, a.cache_hours)
    elif a.cmd == "regime":
        _regime()
    elif a.cmd == "broker":
        from .brokers.sync import cli
        cli(a.action, a.strategy, a.broker, live=a.live, execute=a.execute)


if __name__ == "__main__":
    main()
