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

import numpy as np
import pandas as pd

from ..config import ROOT
from ..data.store import load_market_data
from ..engine import Context, Engine
from ..strategies import registry
from .runner import AccountPaths, _complete_dates


H = 20  # forecast horizon, trading days


def _prices(ctx, d) -> pd.Series:
    """Tradable (unadjusted) closes at d across stocks, funds and leveraged ETFs."""
    parts = [ctx.md.stocks.raw_close, ctx.md.bonds.raw_close]
    if ctx.md.extra is not None:
        parts.append(ctx.md.extra.raw_close)
    out = pd.Series(dtype=float)
    for p in parts:
        if d in p.index:
            out = pd.concat([out, p.loc[d].dropna()])
    return out[~out.index.duplicated()]


def _universe_drift(ctx) -> float:
    """Typical 20-day return of the average stock in the list (trailing 3 years), used to turn the model's
    excess-return forecast into a price target. Clipped to a sane range."""
    c = ctx.md.stocks.close
    r = (c / c.shift(H) - 1).mean(axis=1).dropna().iloc[-756:]
    return float(min(max(r.mean(), -0.02), 0.03)) if len(r) else 0.01


def _levels(strat, ctx, d, targets: dict, px: pd.Series) -> pd.DataFrame:
    """One row per target with its price, and the trend level that would make the strategy exit (ETFs)."""
    from ..letf import LETF_LEVERAGE, LETF_THEME_OF
    rows = []
    ex = ctx.md.extra.close if ctx.md.extra is not None else pd.DataFrame()
    q = ctx.md.bonds.close.get("QQQ")
    for t, w in sorted(targets.items(), key=lambda kv: -kv[1]):
        row = dict(ticker=t, weight=round(float(w), 5), price=float(px.get(t, float("nan"))), kind="stock",
                   exit_rule="", exit_level=float("nan"))
        if t in ("SHY",):
            row.update(kind="cash", exit_rule="T-bill / cash")
        elif t in LETF_LEVERAGE:
            row["kind"] = f"{LETF_LEVERAGE[t]}x ETF ({LETF_THEME_OF.get(t, '')})"
            if t == "TQQQ" and q is not None and type(strat).__name__ == "MacroTrendLETF":
                lvl = float(q.loc[:d].tail(200).mean())
                row.update(exit_rule="sell if QQQ closes below", exit_level=round(lvl, 2))
            elif t in ex:
                lvl = float(ex[t].loc[:d].tail(200).mean() * px.get(t, 0) / ex[t].loc[d]) if ex[t].loc[d] else float("nan")
                row.update(exit_rule="sell if it closes below its 200-day average", exit_level=round(lvl, 2))
        rows.append(row)
    if type(strat).__name__ == "MacroTrendLETF" and "TQQQ" not in targets and q is not None:
        lvl = float(q.loc[:d].tail(200).mean())
        rows.append(dict(ticker="TQQQ", weight=0.0, price=float(px.get("TQQQ", float("nan"))), kind="3x ETF (nasdaq100)",
                         exit_rule="buy back if QQQ closes above", exit_level=round(lvl, 2)))
    return pd.DataFrame(rows)


def _etf_table(strat, ctx, d, targets: dict, px: pd.Series) -> pd.DataFrame | None:
    """Leveraged-theme sleeve: every theme's product, trend, momentum, and whether it is held."""
    if not hasattr(strat, "sleeve") or not hasattr(strat, "_product"):
        return None
    from ..letf import LETF_THEMES
    rows = []
    for theme in LETF_THEMES:
        t = strat._product(theme, d)
        if t is None:
            continue
        p, ma, m = strat.px.at[d, t], strat.ma.at[d, t], strat.mom.at[d, t]
        scale = px.get(t, p) / p if p else 1.0
        rows.append(dict(theme=theme, ticker=t, price=float(px.get(t, p)), ma200=round(float(ma * scale), 2),
                         vs_ma200=float(p / ma - 1) if ma else float("nan"), momentum=float(m),
                         eligible=bool(p > ma and m > 0), weight=round(float(targets.get(t, 0.0)), 5)))
    return pd.DataFrame(rows).sort_values("momentum", ascending=False) if rows else None


def preview(names: list[str], max_age_h: float = 1.0, top: int = 25, ctx: Context | None = None,
            provisional: bool = False) -> dict:
    """provisional=True re-evaluates during the session using today's live (partial) bar as if it were the
    close: prices, forecasts and targets move with the market; the account still trades only on its schedule."""
    ctx = ctx or Context.build(load_market_data(max_age_h=max_age_h))
    d = ctx.dates[-1] if provisional else _complete_dates(ctx.dates)[-1]
    px = _prices(ctx, d)
    drift = _universe_drift(ctx)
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
            tg = info.get("targets", {})
            levels = _levels(strat, ctx, d, tg, px)
            etfs = _etf_table(strat, ctx, d, tg, px)
            r = info.get("ranking")
            for _, sl in getattr(strat, "sleeves", []):         # mixes: take the stock sleeve's ranking
                if etfs is None:
                    etfs = _etf_table(sl, ctx, d, tg, px)
                if not isinstance(r, pd.DataFrame):
                    try:
                        si = sl.decide(d, nav, investable, pd.Series(dtype=float), "preview")
                        r = si.get("ranking") if isinstance(si.get("ranking"), pd.DataFrame) else r
                    except Exception:
                        pass
        pdir = ROOT / "previews" / name
        pdir.mkdir(parents=True, exist_ok=True)
        meta = dict(strategy=name, as_of=str(d.date()), provisional=provisional,
                    generated=pd.Timestamp.now(tz="UTC").isoformat(), horizon_days=H, universe_drift_20d=drift,
                    market_state=info.get("market_state") or info.get("regime"), why=info.get("why"),
                    exposure=info.get("exposure") or info.get("gross_exposure"))
        (pdir / "meta.json").write_text(json.dumps(meta, default=str, indent=1))
        levels.to_csv(pdir / "targets.csv", index=False)
        if etfs is not None:
            etfs.to_csv(pdir / "etfs.csv", index=False)
        if not isinstance(r, pd.DataFrame):
            print(f"[{name}] targets as of {d.date()}{' (provisional, live prices)' if provisional else ''}:")
            print(levels.to_string(index=False))
            out[name] = levels
            continue
        r = r.copy()
        held = set(eng.port.shares)
        r.insert(0, "as_of_close", str(d.date()))
        r["would_hold_weight"] = [round(float(tg.get(t, 0.0)), 5) for t in r.index]
        r["currently_held"] = [t in held for t in r.index]
        price = px.reindex(r.index)
        exp20 = r["mu"].astype(float) + drift
        r["price"] = price.round(4)
        r["entry_limit"] = (price * 1.002).round(2)          # marketable limit used by the execution engine
        r["target_20d"] = (price * (1 + exp20)).round(2)       # expected price in ~20 trading days
        r["good_case_20d"] = (price * np.exp(exp20 + 1.28 * r["sigma_h"].astype(float))).round(2)
        r["bad_case_20d"] = (price * (1 - r["cvar"].astype(float).abs())).round(2)
        r["expected_20d"] = exp20.round(4)
        r.index.name = "ticker"
        r.to_csv(pdir / f"{d.date()}.csv")
        r.to_csv(pdir / "latest.csv")
        out[name] = r
        print(f"\n[{name}] candidates as of {d.date()}{' (PROVISIONAL: live prices)' if provisional else ' close'}"
              f" (for the next session):")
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
        print(f"{'rank':>4s} {'ticker':6s} {'price':>9s} {'target20d':>9s} {'exp':>7s} {'P(top)':>7s} {'weight':>7s}  signals")
        for t, x in r.head(top).iterrows():
            print(f"{int(x['rank']):4d} {t:6s} {x['price']:9.2f} {x['target_20d']:9.2f} {x['expected_20d']:+7.1%} "
                  f"{x['p_top']:7.0%} {x['would_hold_weight']:7.1%}  {str(x['signals'])[:60]}")
        if etfs is not None:
            print("\n  leveraged ETF themes (held if above the 200-day average with positive momentum):")
            print(etfs.head(8).to_string(index=False))
    return out
