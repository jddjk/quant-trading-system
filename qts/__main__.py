"""CLI entry point (also the packaged executable).

  qts                                   interactive menu
  qts strategies                        list registered strategies
  qts paper run [--strategy NAME ...]   update paper accounts (default: paper/ACTIVE)
  qts backtest --strategy NAME [--start 2016-01-04]
  qts compare [--strategies a,b,c] [--start 2016-01-04]
  qts regime                            today's regime diagnostics
  qts autopilot --until YYYY-MM-DD      run paper trading automatically every US trading day until a date
  qts paper live [--watch 300]          estimated account values at live prices (read-only)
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


def _live(watch):
    from .paper.live import show
    show(watch)


def _autopilot(until, strategies, at):
    from datetime import date
    from .autopilot import run
    h, m = (int(x) for x in at.split(":"))
    run(date.fromisoformat(until), strategies, (h, m))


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
        "7": ("Live view of paper accounts (estimated, read-only)", lambda: _live(0)),
        "8": ("Start autopilot (runs every trading day until an end date)",
              lambda: _autopilot(input("end date YYYY-MM-DD: ").strip(), [], "16:45")),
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
    p.add_argument("action", choices=["run", "live"])
    p.add_argument("--watch", type=int, default=0, help="live: refresh every N seconds")
    p.add_argument("--strategy", action="append", default=[], help="repeatable; default: paper/ACTIVE")
    p.add_argument("--cache-hours", type=float, default=0.0, help="reuse cached data younger than this")
    p.add_argument("--home", default=None, help="data folder (default ~/QTS on your PC; the repository in GitHub "
                                                "Actions)")
    sub.add_parser("regime", help="print today's regime diagnostics")
    pv = sub.add_parser("preview", help="daily candidate ranking from the latest close (read-only)")
    pv.add_argument("--strategy", action="append", default=[], help="repeatable; default v5_deep_100")
    pv.add_argument("--top", type=int, default=25)
    pv.add_argument("--provisional", action="store_true",
                    help="re-evaluate now with today's live prices (during the session), not just the last close")
    pv.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    lk = sub.add_parser("lookup", help="a ticker's rank and up/down odds; or --capital USD for a what-if portfolio")
    lk.add_argument("tickers", nargs="*")
    lk.add_argument("--strategy", default="v5_deep_100")
    lk.add_argument("--capital", type=float, default=None, help="show the portfolio the model would hold with this USD")
    lk.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    lf = sub.add_parser("letf", help="leveraged / inverse ETF screener: ranking, bear/base/bull targets, trend duration")
    lf.add_argument("--top", type=int, default=20)
    lf.add_argument("--validate", action="store_true", help="walk-forward check (slow)")
    lf.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    it = sub.add_parser("intel", help="market-intelligence report: new SEC filings, classification, news")
    it.add_argument("--hours", type=float, default=1.0, help="look back this many hours (first run: whole feed)")
    it.add_argument("--no-ai", action="store_true", help="skip the AI filing summaries")
    it.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    nw = sub.add_parser("news", help="news sentiment for tickers (read-only check of the news sources)")
    nw.add_argument("tickers", nargs="+")
    nw.add_argument("--days", type=int, default=7)
    g = sub.add_parser("gui", help="open the dashboard in your browser (http://localhost:8501)")
    g.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    g.add_argument("--port", type=int, default=8501)
    sv = sub.add_parser("service", help="background model runner (hidden, low priority, paper only)")
    sv.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    svg = sv.add_mutually_exclusive_group()
    svg.add_argument("--start", action="store_true")
    svg.add_argument("--stop", action="store_true")
    svg.add_argument("--run", action="store_true", help=argparse.SUPPRESS)
    dk = sub.add_parser("app", help="desktop app: dashboard in its own window; --install shortcuts; --autostart")
    dk.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    dk.add_argument("--port", type=int, default=8501)
    dk.add_argument("--background", action="store_true", help="start the dashboard server only, no window")
    dk.add_argument("--install", action="store_true", help="create desktop and Start-menu shortcuts")
    dk.add_argument("--autostart", choices=["on", "off", "background"], help="open QTS when you sign in")
    ap_ = sub.add_parser("autopilot", help="run paper trading every US trading day until --until")
    ap_.add_argument("--until", required=True, help="last trading day to process, YYYY-MM-DD")
    ap_.add_argument("--strategy", action="append", default=[], help="repeatable; default: all active")
    ap_.add_argument("--at", default="16:45", help="New York time of the daily run (default 16:45)")
    ap_.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    ap_.add_argument("--broker", default=None, choices=["toss", "alpaca"],
                     help="also execute --broker-strategy in this broker each trading day (must be armed)")
    ap_.add_argument("--broker-strategy", default="v5_deep_100")
    ap_.add_argument("--broker-at", default="10:30", help="New York time of the broker step (default 10:30)")
    br = sub.add_parser("broker", help="execute a strategy in a real broker account (docs/TOSS_SETUP.md)")
    br.add_argument("action", choices=["status", "plan", "arm", "disarm", "sync", "liquidate", "guard", "hold", "news-watch", "news-stream", "intraday", "settings"])
    br.add_argument("--broker", default="toss", choices=["toss", "alpaca"])
    br.add_argument("--strategy", default=None,
                    help="default: the strategy currently armed on this broker (else v5_deep_100)")
    br.add_argument("--budget", type=float, default=None, help="USD the system may manage (arm / dry-run plan)")
    br.add_argument("--policy", default="kr_retail_basic", help="instrument policy (qts/brokers/policy.py)")
    br.add_argument("--until", default=None, help="arm: last date live orders are allowed (YYYY-MM-DD)")
    br.add_argument("--execute", action="store_true", help="sync: actually send orders (default: dry run)")
    br.add_argument("--force", action="store_true",
                    help="sync: run maintenance again today (e.g. right after a deposit); normally once a day")
    br.add_argument("--mode", default="sub", choices=["sub", "full"],
                    help="arm: 'full' manages the whole US-stock side of the account (sells unwanted holdings); "
                         "'sub' trades only a --budget sub-account")
    br.add_argument("--reserve-pct", type=float, default=2.0, help="arm (full mode): %% of value kept in cash")
    br.add_argument("--exclude", default="", help="arm / hold: comma-separated tickers never traded (hold list)")
    br.add_argument("--max-slippage", type=float, default=1.5, help="arm: max %% from the live price per order")
    br.add_argument("--sessions", default="regular", choices=["regular", "extended"],
                    help="arm: 'extended' also trades in Toss day / pre / after market (whole-share limit orders only)")
    br.add_argument("--guard-drop", type=float, default=0.0,
                    help="arm: gap guard, %% drop of managed holdings vs last close that triggers selling (0 = off)")
    br.add_argument("--guard-keep", type=float, default=50.0, help="arm: %% of holdings kept when the guard fires")
    br.add_argument("--news-weight", type=float, default=None, help="settings: 0 = ignore news, 1 = default, 2 = double")
    br.add_argument("--news-watch", default=None, choices=["on", "off"], help="settings: react to fresh news intraday")
    br.add_argument("--commission", type=float, default=None, help="settings: commission %% per trade (e.g. 0.25)")
    br.add_argument("--home", default=None, help="data folder (default ~/QTS)")
    a = ap.parse_args(argv)
    import os
    local_paper = a.cmd == "paper" and not os.environ.get("GITHUB_ACTIONS")
    if a.cmd in ("autopilot", "broker", "gui", "app", "service", "preview", "lookup", "intel", "letf") or local_paper:   # local runs keep their own accounts, separate from the repository's
        import os
        from pathlib import Path
        os.environ.setdefault("QTS_HOME", a.home or str(Path.home() / "QTS"))
        if a.home:
            os.environ["QTS_HOME"] = a.home
    if a.cmd == "strategies":
        _strategies()
    elif a.cmd == "backtest":
        _backtest(a.strategy, a.start, a.end)
    elif a.cmd == "compare":
        _compare([s for s in a.strategies.split(",") if s], a.start, a.end)
    elif a.cmd == "paper":
        if a.action == "live":
            _live(a.watch)
        else:
            _paper(a.strategy, a.cache_hours)
    elif a.cmd == "preview":
        from .paper.preview import preview
        preview(a.strategy or ["v5_deep_100"], top=a.top, provisional=a.provisional)
    elif a.cmd == "lookup":
        from .paper.lookup import lookup, what_if
        for t in a.tickers:
            r = lookup(t, a.strategy)
            if not r["found"]:
                print(f"{r['ticker']}: {r['why']}")
                continue
            print(f"\n{r['ticker']} ({r['theme']}) rank {r['rank']}/{r['of']} [{r['source']}]")
            print(f"  P(top 20%) {r['p_top']:.0%}  P(bottom 20%) {r['p_bottom']:.0%}  -> {r['lean']}")
            rng = f", likely range {r['low']:+.1%} .. {r['high']:+.1%}" if r["low"] is not None else ""
            print(f"  expected 20-day return vs the average stock {r['mu']:+.2%}{rng}")
            print(f"  {r['verdict']}")
            if r["signals"]:
                print(f"  why: {r['signals']}")
            if "news" in r:
                print(f"  news {float(r['news']):+.2f} ({int(r.get('news_n', 0))} articles) {r.get('news_headline', '')}")
        if a.capital:
            tbl, m = what_if(a.capital, a.strategy)
            print(f"\nWith ${a.capital:,.0f}: {m['names']} stocks, ${m['invested']:,.0f} invested, "
                  f"${m['cash']:,.0f} cash ({m['source']})")
            print(tbl.to_string(index=False, float_format=lambda x: f"{x:,.4g}"))
    elif a.cmd == "letf":
        if a.validate:
            from .letf_screen.validate import run as _v
            _v()
        else:
            from .letf_screen.model import run as _lf
            _lf(a.top)
    elif a.cmd == "intel":
        from .intel.report import build
        o = build(hours=a.hours, ai=False if a.no_ai else None)
        print(f"intel report: {len(o['filings'])} new filings, AI summaries {o['ai_used']}; "
              f"-> <data folder>/intel/ (dashboard tab 'Market intel')")
    elif a.cmd == "news":
        from .news import news_scores
        for t, v in news_scores([x.upper() for x in a.tickers], days=a.days, cache=False).items():
            print(f"\n{t}: score {v['score']:+.2f} from {v['n']} articles")
            for it in v.get("items", []):
                print(f"  {it['s']:+.2f}  {it['time'][:16]}  {it['source'][:14]:14s} {it['title'][:90]}")
    elif a.cmd == "gui":
        import subprocess
        from pathlib import Path
        app = Path(__file__).resolve().parent / "gui" / "app.py"
        subprocess.run([sys.executable, "-m", "streamlit", "run", str(app), "--server.port", str(a.port),
                        "--browser.gatherUsageStats", "false"], cwd=str(Path(__file__).resolve().parent.parent))
    elif a.cmd == "service":
        from .service import main as _service
        _service(["--start"] if a.start else ["--stop"] if a.stop else ["--run"] if a.run else [])
    elif a.cmd == "app":
        from .desktop import main as _desktop
        _desktop(["--port", str(a.port)] + (["--background"] if a.background else []) +
                 (["--install"] if a.install else []) + (["--autostart", a.autostart] if a.autostart else []))
    elif a.cmd == "autopilot":
        from .service import status as _svc
        if _svc():
            sys.exit("The background model runner is already running (Settings tab, or `qts service --stop`); "
                     "two schedulers would process the same accounts twice.")
        from datetime import date
        from .autopilot import run
        h, m = (int(x) for x in a.at.split(":"))
        bh, bm = (int(x) for x in a.broker_at.split(":"))
        strategies = list(a.strategy)
        if a.broker and strategies and a.broker_strategy not in strategies:
            strategies.append(a.broker_strategy)
        run(date.fromisoformat(a.until), strategies, (h, m),
            broker=(a.broker, a.broker_strategy, (bh, bm)) if a.broker else None)
    elif a.cmd == "regime":
        _regime()
    elif a.cmd == "broker":
        from .brokers import live
        if a.strategy is None:                   # follow the armed strategy (e.g. after switching in the dashboard)
            armed_now = live.armed_strategies(a.broker)
            if a.action == "arm":
                a.strategy = "v5_deep_100"
            elif armed_now:
                a.strategy = armed_now[0][0]
                if a.action in ("status", "plan", "sync", "guard", "liquidate", "disarm"):
                    print(f"(armed strategy: {a.strategy})")
            else:
                a.strategy = "v5_deep_100"
        if a.action == "status":
            live.status(a.broker, a.strategy)
        elif a.action == "plan":
            live.sync(a.broker, a.strategy, execute=False, budget=a.budget, policy=a.policy)
        elif a.action == "arm":
            if not a.until or (a.mode == "sub" and not a.budget):
                raise SystemExit("arm needs --until YYYY-MM-DD (and --budget USD in sub mode)")
            live.arm(a.broker, a.strategy, a.budget, a.policy, a.until, mode=a.mode,
                     reserve_pct=a.reserve_pct / 100, exclude=a.exclude.split(","),
                     max_slippage=a.max_slippage / 100, sessions=a.sessions,
                     guard_drop=a.guard_drop / 100, guard_keep=a.guard_keep / 100)
        elif a.action == "disarm":
            live.disarm(a.broker, a.strategy)
        elif a.action == "sync":
            live.sync(a.broker, a.strategy, execute=a.execute, budget=a.budget, policy=a.policy, force=a.force)
        elif a.action == "liquidate":
            live.liquidate(a.broker, a.strategy)
        elif a.action == "hold":
            st = live.armed_strategies(a.broker)
            name = st[0][0] if st else a.strategy
            print(f"[{name}] hold list: {', '.join(live.set_exclude(a.broker, name, a.exclude.split(','))) or 'none'}")
        elif a.action == "news-watch":
            from .newswatch import watch
            st_ = live.armed_strategies(a.broker)
            r = watch(a.broker, st_[0][0] if st_ else a.strategy)
            for o in r.get("acted", []):
                print(f"news: {'BUY' if o['qty'] > 0 else 'SELL'} {o['ticker']} {abs(o['qty']):.4g} [{o['reason']}]")
            if r.get("pending"):
                print(f"news pending for {', '.join(r['pending'])}: {r.get('why')}")
            elif not r.get("acted"):
                print(f"news watch: no action ({r.get('why') or 'no material new news'})")
        elif a.action == "news-stream":
            from .newsstream import run as stream
            def cur():
                st_ = live.armed_strategies(a.broker)
                return st_[0][0] if st_ else a.strategy
            stream(a.broker, cur)
        elif a.action == "intraday":
            from .intraday.monitor import Monitor
            def cur_():
                st_ = live.armed_strategies(a.broker)
                return st_[0][0] if st_ else a.strategy
            print("intraday risk monitor running (Ctrl+C to stop); state -> <data>/logs/intraday_state.json")
            Monitor(a.broker, cur_).run()
        elif a.action == "settings":
            from .fees import save_settings
            s_ = save_settings(news_weight=a.news_weight,
                               news_watch=None if a.news_watch is None else a.news_watch == "on",
                               commission_rate=None if a.commission is None else a.commission / 100)
            print("settings: " + ", ".join(f"{k}={v}" for k, v in s_.items()))
        elif a.action == "guard":
            r = live.guard(a.broker, a.strategy)
            print(f"[{a.strategy}] gap guard: " + ("FIRED" if r.get("fired") else "no action") +
                  (f", drop {r['drop']:+.1%} vs last close" if "drop" in r else "") + (f" ({r['why']})" if r.get("why") else ""))


def _main():
    try:
        main()
    except Exception as e:                       # friendly message for setup problems instead of a traceback
        from .brokers.toss import TossError
        if isinstance(e, TossError):
            raise SystemExit(f"error: {e}")
        raise


if __name__ == "__main__":
    _main()
