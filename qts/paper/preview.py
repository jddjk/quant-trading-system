"""Daily candidate preview: what the strategy would buy if it rebalanced at the latest close.

    python -m qts preview [--strategy v5_deep_100]

Read-only: the paper account, its model and its state are not modified (the model is used from a temporary
copy). The ranking uses data up to and including the latest COMPLETE US close; it is meant for the NEXT session.
Output: <data folder>/previews/<strategy>/latest.csv and <date>.csv
"""
from __future__ import annotations

import copy
import json
import shutil
import tempfile
from pathlib import Path

import pandas as pd

from ..config import ROOT
from ..data.store import load_market_data
from ..engine import Context, Engine
from ..strategies import registry
from .runner import AccountPaths, _complete_dates


def preview(names: list[str], max_age_h: float = 1.0, top: int = 25, ctx: Context | None = None) -> dict:
    ctx = ctx or Context.build(load_market_data(max_age_h=max_age_h))
    d = _complete_dates(ctx.dates)[-1]
    out = {}
    for name in names:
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
        r = info.get("ranking")
        if not isinstance(r, pd.DataFrame):
            print(f"[{name}] this strategy has no single model ranking to preview")
            continue
        r = r.copy()
        tg = info.get("targets", {})
        held = set(eng.port.shares)
        r.insert(0, "as_of_close", str(d.date()))
        r["would_hold_weight"] = [round(float(tg.get(t, 0.0)), 5) for t in r.index]
        r["currently_held"] = [t in held for t in r.index]
        r.index.name = "ticker"
        pdir = ROOT / "previews" / name
        pdir.mkdir(parents=True, exist_ok=True)
        r.to_csv(pdir / f"{d.date()}.csv")
        r.to_csv(pdir / "latest.csv")
        out[name] = r
        print(f"\n[{name}] candidates as of the {d.date()} close (for the next session):")
        if info.get("market_state"):
            print(f"  market state: {info['market_state'].upper()} -> exposure {info.get('exposure', 1):.0%}  "
                  f"({info.get('why', '')[:120]})")
        if info.get("sector_flow"):
            fl = info["sector_flow"]
            print("  money flowing into: " + ", ".join(f"{k} {v:+.2f}" for k, v in list(fl.items())[:3]) +
                  " | out of: " + ", ".join(f"{k} {v:+.2f}" for k, v in list(fl.items())[-2:]))
        if info.get("news_veto"):
            print(f"  news veto (no new buys): {', '.join(info['news_veto'])}")
        if info.get("news_error"):
            print(f"  news unavailable: {info['news_error']}")
        print(f"{'rank':>4s} {'ticker':6s} {'P(top20%)':>9s} {'E[20d exc]':>10s} {'weight':>7s}  signals")
        for t, x in r.head(top).iterrows():
            nw = f" news {x['news']:+.2f}" if "news" in r and pd.notna(x.get("news")) else ""
            print(f"{int(x['rank']):4d} {t:6s} {x['p_top']:9.0%} {x['mu']:+10.2%} {x['would_hold_weight']:7.1%}  "
                  f"{nw} {str(x['signals'])[:70]}")
    return out
