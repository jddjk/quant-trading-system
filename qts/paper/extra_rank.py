"""Model ranks for stocks OUTSIDE the 100-stock list: what each strategy would say if the stock were in it.

    python -m qts.paper.extra_rank PLUG SM --strategy v5_deep_100 --strategy v7_adaptive_fee

The stocks are added to the model's universe for one decision (latest close), with the account's own model and
state, exactly like the daily preview: features are ranked against the 100 stocks plus the added ones, the model
gives P(top/bottom 20%), the expected 20-day excess return and the tail loss, and the optimizer gives the weight
it would hold. Nothing is traded or saved to the account; the real system still never buys these stocks.

Results: <data folder>/previews/_extra/<TICKER>.json, one entry per strategy, reused until the next close.
Read-only: the model is used from a temporary copy (a stale model is refit on the copy and thrown away).
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import tempfile
import time
from pathlib import Path

import pandas as pd

from ..config import CFG, ROOT

OUT = ROOT / "previews" / "_extra"


def market_data_with(extra: list[str], max_age_h: float = 12.0):
    """The cached market data with `extra` tickers added to the stock panel."""
    from ..data.base import Panel
    from ..data.store import MarketData, load_market_data
    from ..data.yahoo import YahooProvider
    md = load_market_data(max_age_h=max_age_h)
    new = [t for t in extra if t not in md.stocks.close.columns]
    if not new:
        return md, []
    p = YahooProvider().daily_panel(new, CFG.start)
    idx = md.stocks.close.index
    got = [t for t in new if t in p.close.columns and p.close[t].notna().sum() > 0]
    stocks = Panel(**{f: pd.concat([getattr(md.stocks, f), getattr(p, f).reindex(idx)[got]], axis=1)
                      for f in Panel.FIELDS})
    return MarketData(stocks, md.bonds, md.context, md.macro, md.extra), got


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
        out[t] = dict(found=True, rank=int(x["rank"]), of=int(len(r)), p_top=float(x["p_top"]),
                      p_bottom=float(x["p_bottom"]), mu=float(x["mu"]), cvar=float(x["cvar"]),
                      sigma_h=float(x["sigma_h"]), weight=round(float(tg.get(t, 0.0)), 5),
                      signals=str(x.get("signals", "") or ""), price=price,
                      target_20d=round(price * (1 + float(x["mu"]) + drift), 2) if price == price else None)
    return out


def score(tickers: list[str], strategies: list[str], max_age_h: float = 12.0) -> dict:
    from ..engine import Context
    from .preview import _complete_dates, _prices, _universe_drift
    tickers = [t.strip().upper() for t in tickers if t.strip()]
    md, got = market_data_with(tickers, max_age_h)
    ctx = Context.build(md)
    d = _complete_dates(ctx.dates)[-1]
    px, drift = _prices(ctx, d), _universe_drift(ctx)
    res = {t: {"as_of": str(d.date()), "strategies": {}} for t in tickers}
    for t in tickers:
        if t not in got and t not in md.stocks.close.columns:
            res[t]["error"] = "no price data from Yahoo"
    for s in strategies:
        try:
            rows = _strategy_rows(s, ctx, d, [t for t in tickers if "error" not in res[t]], drift, px)
        except Exception as e:                                     # one strategy failing must not stop the rest
            rows = {t: dict(found=False, why=f"error: {e}") for t in tickers}
        for t, v in rows.items():
            res[t]["strategies"][s] = v
    OUT.mkdir(parents=True, exist_ok=True)
    for t, v in res.items():
        v["generated"] = pd.Timestamp.now(tz="UTC").isoformat()
        (OUT / f"{t}.json").write_text(json.dumps(v, indent=1, default=str))
    return res


def cached(ticker: str) -> dict | None:
    p = OUT / f"{ticker.upper()}.json"
    return json.loads(p.read_text()) if p.exists() else None


def running(ticker: str) -> bool:
    p = OUT / f"{ticker.upper()}.running"
    return p.exists() and time.time() - p.stat().st_mtime < 1800


def start_background(ticker: str, strategies: list[str]) -> bool:
    """Score one ticker in a separate low-priority process (the dashboard does not wait)."""
    import subprocess
    import sys
    t = ticker.upper()
    if running(t):
        return False
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{t}.running").write_text("running")
    args = [sys.executable, "-m", "qts.paper.extra_rank", t] + sum((["--strategy", s] for s in strategies), [])
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
    env = dict(os.environ, QTS_THREADS=os.environ.get("QTS_THREADS", "2"), OMP_NUM_THREADS="2")
    log = open(OUT / f"{t}.log", "w")
    subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, creationflags=flags, env=env,
                     cwd=str(Path(__file__).resolve().parents[2]))
    return True


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("tickers", nargs="+")
    ap.add_argument("--strategy", action="append", default=[])
    a = ap.parse_args(argv)
    try:
        res = score(a.tickers, a.strategy or ["v5_deep_100"])
        for t, v in res.items():
            print(t, v.get("error") or {s: (x.get("rank"), x.get("of")) for s, x in v["strategies"].items()})
    finally:
        for t in a.tickers:
            (OUT / f"{t.upper()}.running").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
