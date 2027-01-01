"""Model ranks for stocks OUTSIDE the 100-stock list: what each strategy would say if the stock were in it.

    python -m qts.paper.extra_rank PLUG SM --strategy v5_deep_100 --strategy v7_adaptive_fee
    python -m qts.paper.extra_rank --worker        # the dashboard's queue: score queued tickers, one process

The stocks are added to the model's universe for one decision (latest close), with the account's own model and
state, exactly like the daily preview: features are ranked against the 100 stocks plus the added ones, the model
gives P(top/bottom 20%), the expected 20-day excess return and the tail loss, and the optimizer gives the weight
it would hold. Nothing is traded or saved to the account; the real system still never buys these stocks.

Each entry has the same numbers as the daily preview: rank / of, P(top / bottom 20%), expected 20-day excess return,
tail loss, would-hold weight, and the price levels (entry limit, 20-day target, good / bad case).

Results: <data folder>/previews/_extra/<TICKER>.json, one entry per strategy, written after each strategy (so the
dashboard shows them as they come; "pending" lists the strategies still to run), reused until the next close.
Read-only: the model is used from a temporary copy (a stale model is refit on the copy and thrown away).
Queue: start_background() drops <TICKER>.queued and starts one low-priority worker if none runs; the worker scores
everything queued together (one data load for all tickers) until the queue is empty.
"""
from __future__ import annotations

import argparse
import copy
import math
import json
import os
import shutil
import tempfile
import time
from pathlib import Path

import pandas as pd

from ..config import CFG, ROOT

OUT = ROOT / "previews" / "_extra"
MIN_HISTORY = 252          # trading days the models' inputs need (12-month momentum, yearly volatility)


def _without(panel, cols: list[str]):
    from ..data.base import Panel
    if panel is None or not any(c in panel.close.columns for c in cols):
        return panel
    return Panel(**{f: getattr(panel, f).drop(columns=[c for c in cols if c in getattr(panel, f).columns])
                    for f in Panel.FIELDS})


def conflicts(md, tickers: list[str]) -> set[str]:
    """Tickers the models already trade as funds (bond / leveraged-ETF panels): scored as a stock one at a time."""
    have = set(md.bonds.close.columns) | (set(md.extra.close.columns) if md.extra is not None else set())
    return {t for t in tickers if t in have and t not in md.stocks.close.columns}


def market_data_with(extra: list[str], max_age_h: float = 12.0, md=None):
    """The cached market data with `extra` tickers added to the stock panel. A ticker the models hold as a fund
    (SOXL, TLT, ...) is taken out of the fund panels for this what-if decision (a column may appear only once)."""
    from ..data.base import Panel
    from ..data.store import MarketData, load_market_data
    from ..data.yahoo import YahooProvider
    md = md or load_market_data(max_age_h=max_age_h)
    new = [t for t in extra if t not in md.stocks.close.columns]
    if not new:
        return md, []
    p = YahooProvider().daily_panel(new, CFG.start)
    idx = md.stocks.close.index
    got = [t for t in new if t in p.close.columns and p.close[t].notna().sum() > 0]
    stocks = Panel(**{f: pd.concat([getattr(md.stocks, f), getattr(p, f).reindex(idx)[got]], axis=1)
                      for f in Panel.FIELDS})
    return MarketData(stocks, _without(md.bonds, got), md.context, md.macro, _without(md.extra, got)), got


def _strategy_rows(name: str, ctx, d, extra: list[str], drift: float, px: pd.Series) -> dict:
    from ..engine import Engine
    from ..strategies import registry
    from .runner import AccountPaths
    acct = AccountPaths.for_strategy(name)
    saved = json.loads(acct.state.read_text()) if acct.state.exists() else {}
    strat = registry.get(name)
    with tempfile.TemporaryDirectory() as tmp:
        mdir = Path(tmp) / "model"
        if acct.model_dir.exists():
            shutil.copytree(acct.model_dir, mdir)
        strat.bind(ctx, "paper", model_dir=mdir, state=copy.deepcopy(saved.get("strategy")))
        eng = Engine(ctx, strat, mode="raw", state=copy.deepcopy(saved.get("engine")))
        close = eng._last_close(d)
        nav = eng.port.value(close)
        investable = max(nav - eng.port.dry_powder, 1.0)
        info = strat.decide(d, nav, investable, eng.port.weights(close, investable), "preview")
        tg, r = info.get("targets", {}), info.get("ranking")
        for _, sl in getattr(strat, "sleeves", []):             # mixes: the stock sleeve's ranking
            if not isinstance(r, pd.DataFrame):
                try:
                    si = sl.decide(d, nav, investable, pd.Series(dtype=float), "preview")
                    r = si.get("ranking") if isinstance(si.get("ranking"), pd.DataFrame) else r
                except Exception:
                    pass
    if not isinstance(r, pd.DataFrame):
        return {t: dict(found=False, why="this strategy does not rank single stocks") for t in extra}
    out = {}
    for t in extra:
        if t not in r.index:
            out[t] = dict(found=False, why="not enough price history for the model (it needs about a year)")
            continue
        x = r.loc[t]
        price = float(px.get(t, float("nan")))
        out[t] = dict(found=True, rank=int(x["rank"]), of=int(len(r)), alpha=float(x["alpha"]),
                      G=float(x["G"]), p_top=float(x["p_top"]),
                      p_bottom=float(x["p_bottom"]), mu=float(x["mu"]), cvar=float(x["cvar"]),
                      sigma_h=float(x["sigma_h"]), weight=round(float(tg.get(t, 0.0)), 5),
                      signals=str(x.get("signals", "") or ""), **levels(price, float(x["mu"]), float(x["sigma_h"]),
                                                                          float(x["cvar"]), drift))
    return out


def levels(price: float, mu: float, sigma_h: float, cvar: float, drift: float) -> dict:
    """The daily preview's price levels (qts.paper.preview): expected 20-day return = mu + the list's typical drift."""
    exp20 = mu + drift
    ok = price == price and price > 0
    r = (lambda v: round(v, 2) if ok and math.isfinite(v) else None)
    return dict(price=price if ok else None, expected_20d=round(exp20, 4), entry_limit=r(price * 1.002),
                target_20d=r(price * (1 + exp20)), good_case_20d=r(price * math.exp(exp20 + 1.28 * sigma_h)),
                bad_case_20d=r(price * (1 - abs(cvar))))


def vol_range(close: pd.Series, price: float, drift: float, h: int = 20) -> dict | None:
    """No-model price levels for a stock too new for the models: the same levels as the daily preview with no
    view on the stock (expected 20-day return = the list's typical drift), the spread from its own daily moves.
    None with under 20 days of history."""
    r = close.dropna().pct_change().dropna()
    if len(r) < 20:
        return None
    if not (price == price and price > 0):
        price = float(close.dropna().iloc[-1])
    sigma_h = float(r.std() * math.sqrt(h))
    rh = (1 + r).rolling(h).apply(lambda x: x.prod(), raw=True).dropna() - 1 if len(r) > h + 20 else pd.Series(dtype=float)
    tail = rh[rh <= rh.quantile(0.05)].mean() if len(rh) >= 20 else -1.65 * sigma_h * 1.25
    return dict(days=int(len(r) + 1), sigma_20d=round(sigma_h, 4), **levels(price, 0.0, sigma_h, float(tail), drift))


def _atomic_write(p: Path, text: str):
    """Write via a temporary file and a rename, so the dashboard never reads a half-written (empty) file."""
    tmp = p.with_name(f"{p.name}.{os.getpid()}.tmp")
    tmp.write_text(text)
    for i in range(20):
        try:
            os.replace(tmp, p)
            return
        except PermissionError:                     # Windows: a reader has the file open for a moment
            time.sleep(0.05 * (i + 1))
    tmp.unlink(missing_ok=True)


def _write(res: dict, pending: list[str]):
    OUT.mkdir(parents=True, exist_ok=True)
    for t, v in res.items():
        v["generated"] = pd.Timestamp.now(tz="UTC").isoformat()
        v["pending"] = list(pending)
        _atomic_write(OUT / f"{t}.json", json.dumps(v, indent=1, default=str))
        rp = OUT / f"{t}.running"
        if rp.exists():
            rp.touch()                                              # still alive


def score(tickers: list[str], strategies: list[str], max_age_h: float = 12.0) -> dict:
    from ..data.store import load_market_data
    from ..engine import Context
    from .preview import _complete_dates, _prices, _universe_drift
    tickers = list(dict.fromkeys(t.strip().upper() for t in tickers if t.strip()))
    base = load_market_data(max_age_h=max_age_h)
    alone = conflicts(base, tickers)
    if alone and len(tickers) > 1:                     # fund tickers one by one, the rest together
        out = {}
        for t in sorted(alone):
            out |= score([t], strategies, max_age_h)
        rest = [t for t in tickers if t not in alone]
        return out | (score(rest, strategies, max_age_h) if rest else {})
    md, got = market_data_with(tickers, max_age_h, md=base)
    ctx = Context.build(md)
    d = _complete_dates(ctx.dates)[-1]
    px, drift = _prices(ctx, d), _universe_drift(ctx)
    res = {t: {"as_of": str(d.date()), "strategies": {}} for t in tickers}
    for t in tickers:
        if t not in got and t not in md.stocks.close.columns:
            res[t]["error"] = "no price data from Yahoo"
        elif (n := int(md.stocks.close[t].loc[:d].notna().sum())) < MIN_HISTORY:
            res[t]["error"] = (f"only {n} trading days of price history; the models need about a year "
                               f"({MIN_HISTORY}+ days) to compute their inputs")
            res[t]["vol_range"] = vol_range(md.stocks.close[t].loc[:d], float(px.get(t, float("nan"))), drift)
        old = cached(t) or {}                                      # keep earlier results until each is redone
        if old.get("as_of") == res[t]["as_of"] and "error" not in res[t]:
            res[t]["strategies"] = {k: v for k, v in old.get("strategies", {}).items() if k not in strategies}
    _write(res, strategies)
    for i, s in enumerate(strategies):
        ok = [t for t in tickers if "error" not in res[t]]
        try:
            rows = _strategy_rows(s, ctx, d, ok, drift, px) if ok else {}
        except Exception as e:                                     # one strategy failing must not stop the rest
            rows = {t: dict(found=False, why=f"error: {e}") for t in ok}
        for t, v in rows.items():
            res[t]["strategies"][s] = v
        _write(res, strategies[i + 1:])
    return res


def cached(ticker: str) -> dict | None:
    """The saved scores, or None. A file caught mid-write (older workers wrote in place) or damaged is retried
    briefly, then treated as missing so the dashboard recomputes it instead of failing."""
    p = OUT / f"{ticker.upper()}.json"
    for i in range(3):
        if not p.exists():
            return None
        try:
            v = json.loads(p.read_text())
            return v if isinstance(v, dict) else None
        except (OSError, ValueError):
            time.sleep(0.1 * (i + 1))
    return None


def _fresh(p: Path, secs: float = 1800) -> bool:
    return p.exists() and time.time() - p.stat().st_mtime < secs


def running(ticker: str) -> bool:
    """Queued or being scored (a .running file is touched after every strategy, so 30 min means it died)."""
    t = ticker.upper()
    return _fresh(OUT / f"{t}.running") or (_fresh(OUT / f"{t}.queued", 6 * 3600) and worker_alive())


def started(ticker: str) -> bool:
    """The worker has picked this ticker up (it is being scored, not just waiting in the queue)."""
    return _fresh(OUT / f"{ticker.upper()}.running")


def queued(ticker: str) -> bool:
    return (OUT / f"{ticker.upper()}.queued").exists()


WORKER = OUT / "_worker.json"


def worker_alive() -> bool:
    try:
        w = json.loads(WORKER.read_text())
    except Exception:
        return False
    try:
        import psutil
        return psutil.pid_exists(int(w["pid"])) and _fresh(WORKER, 2 * 3600)
    except Exception:
        return _fresh(WORKER, 1800)


def start_background(ticker: str, strategies: list[str]) -> bool:
    """Queue one ticker for scoring and make sure one low-priority worker process runs (the dashboard does not
    wait). Several tickers opened at once are scored together by the same worker."""
    import subprocess
    import sys
    t = ticker.upper()
    if _fresh(OUT / f"{t}.running"):
        return False
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{t}.queued").write_text(json.dumps(list(strategies)))
    if worker_alive():
        return True
    WORKER.write_text(json.dumps({"pid": -1, "started": time.time()}))   # claimed; the worker writes its pid
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
    env = dict(os.environ, QTS_THREADS=os.environ.get("QTS_THREADS", "2"), OMP_NUM_THREADS="2")
    log = open(OUT / "_worker.log", "a")
    pr = subprocess.Popen([sys.executable, "-m", "qts.paper.extra_rank", "--worker"], stdout=log,
                          stderr=subprocess.STDOUT, creationflags=flags, env=env,
                          cwd=str(Path(__file__).resolve().parents[2]))
    WORKER.write_text(json.dumps({"pid": pr.pid, "started": time.time()}))
    return True


def take_queue() -> tuple[list[str], list[str]]:
    """Queued tickers (now marked running) and the union of their strategies, in first-asked order."""
    tickers, strategies = [], []
    for q in sorted(OUT.glob("*.queued"), key=lambda p: p.stat().st_mtime):
        t = q.stem
        try:
            ss = json.loads(q.read_text())
        except Exception:
            ss = []
        (OUT / f"{t}.running").write_text("running")
        q.unlink(missing_ok=True)
        tickers.append(t)
        strategies += [s for s in ss if s not in strategies]
    return tickers, strategies


def worker():
    """Score whatever is queued, then look again; exit when the queue is empty."""
    WORKER.write_text(json.dumps({"pid": os.getpid(), "started": time.time()}))
    try:
        while True:
            tickers, strategies = take_queue()
            if not tickers:
                return
            WORKER.touch()
            try:
                score(tickers, strategies or ["v5_deep_100"])
            except Exception as e:
                print("error", tickers, e, flush=True)
            finally:
                for t in tickers:
                    (OUT / f"{t}.running").unlink(missing_ok=True)
    finally:
        WORKER.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("tickers", nargs="*")
    ap.add_argument("--strategy", action="append", default=[])
    ap.add_argument("--worker", action="store_true")
    a = ap.parse_args(argv)
    if a.worker:
        return worker()
    try:
        res = score(a.tickers, a.strategy or ["v5_deep_100"])
        for t, v in res.items():
            print(t, v.get("error") or {s: (x.get("rank"), x.get("of")) for s, x in v["strategies"].items()})
    finally:
        for t in a.tickers:
            (OUT / f"{t.upper()}.running").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
