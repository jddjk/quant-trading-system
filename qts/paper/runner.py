"""Forward paper trading: one call per trading day, one account per strategy.

* Uses the SAME Engine as the backtest, in "raw" price mode (real tradable
  prices, explicit dividends and splits).
* Decisions are made with data up to today's close and filled at the NEXT
  day's open, so the track record cannot contain look-ahead.
* Catches up automatically if runs were missed.
* A day on which a held or queued ticker has no price is not processed: that
  account saves nothing and catches up in the next run (`_check_account`).
* Each account lives in paper/<strategy>/ and is pinned to the strategy's
  fingerprint: if the strategy definition changes, the run refuses, so a track
  record can never be silently altered. Retire a strategy by removing it from
  paper/ACTIVE (its files stay as history).
"""
from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from ..backtest.metrics import benchmarks, perf
from ..backtest.report import equity_chart, fmt_stats
from ..config import CFG, MODELS_DIR, PAPER_DIR
from ..data.store import load_market_data
from ..engine import Context, Engine
from ..strategies import registry

ACTIVE_FILE = PAPER_DIR / "ACTIVE"
DEFAULT_ACTIVE = ["v1_decile_lgbm", "v2_residual_robust", "base_momentum_12_1", "base_regime_qqq",
                  "v3_alpha_trend", "v3_alpha_trend_lev130", "v4_risk1_130", "v4_risk2_220", "v4_risk3_300",
                  "v5_meta_kelly_shift", "v5_deep_ens_100", "v5_deep_100", "v5_deep_ens_130", "v5_deep_ens_220",
                  "v6_adaptive_100", "v6_adaptive_lev150", "v7_deep_fee", "v7_adaptive_fee",
                  "v7_adaptive_fee_lev150", "macro_trend_tqqq",
                  "v8_mix_stocks_tqqq", "v8_mix_lev150_tqqq", "v8_deep_ens_220_fee", "macro_trend_tqqq_aggr",
                  "macro_trend_tqqq_vix"]


@dataclass
class AccountPaths:
    root: Path
    model_dir: Path

    @classmethod
    def for_strategy(cls, name: str, paper_dir: Path = PAPER_DIR, models_dir: Path = MODELS_DIR):
        return cls(paper_dir / name, models_dir / name)

    @property
    def state(self): return self.root / "state.json"
    @property
    def ledger(self): return self.root / "ledger.csv"
    @property
    def trades(self): return self.root / "trades.csv"
    @property
    def decisions(self): return self.root / "decisions.jsonl"
    @property
    def report(self): return self.root / "REPORT.md"


def _complete_dates(dates: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Drop today's bar if the US session hasn't closed yet (partial bar)."""
    ny = datetime.now(ZoneInfo("America/New_York"))
    if len(dates) and dates[-1].date() == ny.date() and (ny.hour, ny.minute) < (16, 20):
        return dates[:-1]
    return dates


def _jsonable(o):
    if isinstance(o, pd.DataFrame):
        return o.reset_index().to_dict(orient="records")
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, pd.Timestamp):
        return str(o.date())
    return str(o)


def active_strategies() -> list[str]:
    if ACTIVE_FILE.exists():
        return [l.strip() for l in ACTIVE_FILE.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return list(DEFAULT_ACTIVE)


def migrate_legacy_layout(paper_dir: Path = PAPER_DIR, models_dir: Path = MODELS_DIR):
    """v0 layout (single account in paper/ + models/current) -> paper/v1_decile_lgbm/."""
    old_state = paper_dir / "state.json"
    if not old_state.exists():
        return
    acct = AccountPaths.for_strategy("v1_decile_lgbm", paper_dir, models_dir)
    acct.root.mkdir(parents=True, exist_ok=True)
    for f in ("ledger.csv", "trades.csv", "decisions.jsonl", "REPORT.md", "equity.png"):
        if (paper_dir / f).exists():
            shutil.move(str(paper_dir / f), str(acct.root / f))
    old = json.loads(old_state.read_text())
    meta, eng = old.get("meta", {}), old.get("engine", {})
    strategy_state = dict(calibrator=eng.pop("aci", {}), open_preds=eng.pop("open_preds", []),
                          score_hist=eng.pop("score_hist", []),
                          model_meta={"fit_date": meta.pop("model_fit_pos_date", None),
                                      "train_end": meta.pop("model_train_end", None)})
    meta["fingerprint"] = registry.get("v1_decile_lgbm").fingerprint()
    meta["strategy"] = "v1_decile_lgbm"
    acct.state.write_text(json.dumps(dict(meta=meta, engine=eng, strategy=strategy_state), indent=1))
    old_state.unlink()
    if (models_dir / "current").exists():
        acct.model_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(models_dir / "current"), str(acct.model_dir))
    print("[paper] migrated legacy single-account layout to paper/v1_decile_lgbm/")


class MissingPriceError(RuntimeError):
    """An account cannot be valued or traded today; nothing may be saved."""


def _check_account(name: str, eng: Engine, date) -> None:
    """Refuse a day on which a held or queued ticker has no price at all, or the books are not finite numbers.

    The engine skips a holding without a price, so the NAV would silently drop by its value (and could trigger the
    hard stop), and a fill on that day would turn cash and every share count into NaN for good. The account keeps its
    last good state instead and catches up in the next run that has the prices."""
    last = eng._last_close(date)
    want = {t for t, s in eng.port.shares.items() if s} | {t for t, w in (eng.pending or {}).get("targets", {}).items() if w}
    gone = sorted(t for t in want if not np.isfinite(last.get(t, np.nan)))
    if gone:
        raise MissingPriceError(f"no price for {', '.join(gone)} on {date.date()}; account left unchanged, "
                                "the next run catches up")
    books = [eng.port.cash, eng.port.dry_powder, *eng.port.shares.values(), *(eng.pending or {}).get("targets", {}).values()]
    if not np.isfinite(np.array(books, dtype=float)).all():
        raise MissingPriceError(f"cash, shares or targets are not finite on {date.date()}; account left unchanged")


def run_account(name: str, ctx: Context, dates: pd.DatetimeIndex, acct: AccountPaths,
                _test_init_date: str | None = None) -> dict:
    strat = registry.get(name)
    saved = json.loads(acct.state.read_text()) if acct.state.exists() else {}
    meta = saved.get("meta", {})
    fp = strat.fingerprint()
    if meta.get("fingerprint") and meta["fingerprint"] != fp:
        raise RuntimeError(
            f"[{name}] strategy definition changed (account {meta['fingerprint']} != code {fp}). "
            "Existing track records are immutable: register the new logic under a NEW strategy name.")
    strat.bind(ctx, "paper", model_dir=acct.model_dir, state=saved.get("strategy"))
    eng = Engine(ctx, strat, mode="raw", state=saved.get("engine"))
    if not meta.get("start_date"):
        todo = dates[-1:] if _test_init_date is None else dates[dates >= _test_init_date]
        meta.update(start_date=str(todo[0].date()), fingerprint=fp, strategy=name)
        print(f"[{name}] starting new paper account on {todo[0].date()} with ${CFG.nav0:,.0f}")
    else:
        todo = dates[dates > pd.Timestamp(meta["last_processed"])]
    if len(todo) == 0:
        print(f"[{name}] nothing new to process")
    _check_account(name, eng, dates[-1])              # also when there is nothing new: never re-save broken books
    for d in todo:
        _check_account(name, eng, d)
        info = eng.step(d)
        _check_account(name, eng, d)
        print(f"[{name}] {d.date()} NAV ${eng.ledger[-1]['nav']:,.2f} regime={eng.ledger[-1]['regime']}"
              + (f" -> new targets ({info['reason']})" if info else ""))
        meta["last_processed"] = str(d.date())
    acct.root.mkdir(parents=True, exist_ok=True)
    if eng.ledger:
        new = pd.DataFrame(eng.ledger)
        new["date"] = pd.to_datetime(new["date"]).dt.date.astype(str)
        old = pd.read_csv(acct.ledger) if acct.ledger.exists() else pd.DataFrame()
        pd.concat([old, new]).drop_duplicates("date", keep="last").to_csv(acct.ledger, index=False)
    if eng.trades:
        t = pd.DataFrame(eng.trades)
        t["date"] = pd.to_datetime(t["date"]).dt.date.astype(str)
        t.to_csv(acct.trades, mode="a", header=not acct.trades.exists(), index=False)
    with acct.decisions.open("a") as f:
        for info in eng.decisions:
            f.write(json.dumps({k: v for k, v in info.items() if k != "ranking"}, default=_jsonable) + "\n")
    ranked = [i for i in eng.decisions if isinstance(i.get("ranking"), pd.DataFrame)]
    if ranked:                                   # latest full candidate list with reasons (GUI / audit)
        last = ranked[-1]
        cand = last["ranking"].copy()
        tg = last.get("targets", {})
        cand.insert(0, "decision_date", last["date"])
        cand["target_weight"] = [round(float(tg.get(t, 0.0)), 5) for t in cand.index]
        cand.index.name = "ticker"
        cand.to_csv(acct.root / "candidates.csv")
    acct.state.write_text(json.dumps(dict(meta=meta, engine=eng.state(), strategy=strat.state()),
                                     default=_jsonable, indent=1))
    return write_report(name, strat, ctx, eng, meta, acct)


def run(strategies: list[str] | None = None, max_age_h: float = 0.0, paper_dir: Path = PAPER_DIR,
        models_dir: Path = MODELS_DIR, _test_init_date: str | None = None) -> None:
    paper_dir.mkdir(parents=True, exist_ok=True)
    migrate_legacy_layout(paper_dir, models_dir)
    names = strategies or active_strategies()
    md = load_market_data(max_age_h=max_age_h)
    no_index = [t for t in md.context.close if not md.context.close[t].notna().any()]
    if no_index:          # every account's regime depends on these
        raise SystemExit(f"no prices for {', '.join(no_index)}: nothing processed, the next run catches up")
    ctx = Context.build(md)
    dates = _complete_dates(ctx.dates)
    summaries, errors = [], []
    for name in names:
        try:
            summaries.append(run_account(name, ctx, dates, AccountPaths.for_strategy(name, paper_dir, models_dir),
                                         _test_init_date))
        except Exception as e:   # one broken strategy must not stop the others
            print(f"[{name}] ERROR: {e}")
            errors.append((name, str(e)))
    write_leaderboard(summaries, errors, md, paper_dir)
    if errors:
        raise SystemExit(f"{len(errors)} strategy account(s) failed: {[n for n, _ in errors]}")


# ------------------------------------------------------------------ reporting
def write_report(name, strat, ctx, eng: Engine, meta: dict, acct: AccountPaths) -> dict:
    md = ctx.md
    led = pd.read_csv(acct.ledger, parse_dates=["date"]).set_index("date")
    start, end = led.index[0], led.index[-1]
    bm = benchmarks(md, start, end)
    navs = pd.concat([led["nav"] / CFG.nav0, bm], axis=1).rename(columns={"nav": "Strategy"}).ffill()
    rf = md.bonds.close["SHY"].pct_change().loc[start:end]
    stats = pd.DataFrame({k: perf(navs[k], rf) for k in navs}).T if len(navs) > 2 else pd.DataFrame()
    if len(navs) > 1:
        equity_chart(navs, led["regime"], acct.root / "equity.png", f"{name}: live paper trading since {start.date()}",
                     log=False)
    close = eng._last_close(end)
    nav = eng.port.value(close)
    w = eng.port.weights(close, nav).sort_values(ascending=False)
    hold = "\n".join(f"| {t} | {eng.port.shares[t]:.3f} | ${close[t]:,.2f} | {v*100:.1f}% |" for t, v in w.items())
    reg = ctx.regime.loc[end]
    pend = eng.pending["targets"] if eng.pending else {}
    pend_s = ", ".join(f"{k} {v*100:.1f}%" for k, v in sorted(pend.items(), key=lambda x: -x[1])) or "none"
    ret = nav / CFG.nav0 - 1
    cal = getattr(strat, "cal", None)
    cal_s = (f"* Calibration ({type(cal).__name__}): risk multiplier {cal.risk_multiplier():.2f}, "
             f"realised coverage {cal.coverage*100:.1f}%\n" if cal is not None and cal.n else "")
    mm = getattr(strat, "model_meta", {}) or {}
    text = f"""# Paper account: `{name}`

{strat.description}

**Start:** {meta['start_date']} with ${CFG.nav0:,.0f} (simulated) | **Last update:** {end.date()} |
**Trading days:** {len(led)} | **Fingerprint:** `{meta.get('fingerprint')}`

**NAV: ${nav:,.2f} ({ret*100:+.2f}%)** | Cash ${eng.port.cash:,.2f}

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

{fmt_stats(stats) if len(stats) else "_Needs at least 3 trading days._"}

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **{reg.regime.upper()}**

* Triggers: {reg.why or "none"}
* VIX {reg.vix:.1f}, VIX/VIX3M {reg.term:.2f}, SPY vs 200d {reg.spy_200*100:+.1f}%,
  BOCPD short-run prob {reg.cp_prob:.2f}, shift (Mahalanobis^2) {reg.maha:.1f}
{cal_s}* Model trained through: {mm.get('train_end') or 'n/a (no model)'}

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
{hold or "| (cash only) | | | |"}

## Orders queued for next open

{pend_s}
"""
    acct.report.write_text(text)
    print(f"[{name}] report written: NAV ${nav:,.2f} ({ret*100:+.2f}%)")
    s = stats.loc["Strategy"].to_dict() if len(stats) else {}
    from ..fees import after_fees
    tr = pd.read_csv(acct.trades) if acct.trades.exists() else None
    nav_fee = float(after_fees(led["nav"], tr, 0.0025).iloc[-1]) if len(led) else nav
    return dict(name=name, ret_fee=nav_fee / CFG.nav0 - 1, start=meta["start_date"], end=str(end.date()), nav=nav, ret=ret,
                sharpe=s.get("sharpe"), mdd=s.get("max_drawdown"), days=len(led), description=strat.description,
                spy=(bm["SPY"].iloc[-1] - 1) if len(bm) else None)


def write_leaderboard(summaries: list[dict], errors, md, paper_dir: Path):
    rows = sorted(summaries, key=lambda r: -r["ret"])
    f = lambda v, pct=False: "" if v is None or (isinstance(v, float) and np.isnan(v)) else (f"{v*100:+.2f}%" if pct else f"{v:.2f}")
    lines = ["# Paper-trading leaderboard", "",
             "Every strategy trades its own simulated $100,000 account with identical data, costs and execution.",
             "Accounts started on different dates are not directly comparable; compare each to SPY over its own period.", "",
             "'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.", "",
             "| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| [{r['name']}]({r['name']}/REPORT.md) | {r['start']} | {r['days']} | {f(r['ret'], 1)} | "
                     f"{f(r.get('ret_fee'), 1)} | "
                     f"{f(r['spy'], 1)} | {f(r['sharpe'])} | {f(r['mdd'], 1)} | ${r['nav']:,.0f} |")
    if errors:
        lines += ["", "## Errors in last run", ""] + [f"* `{n}`: {e}" for n, e in errors]
    lines += ["", "## Strategy descriptions", ""] + [f"* **{r['name']}**: {r['description']}" for r in rows]
    (paper_dir / "LEADERBOARD.md").write_text("\n".join(lines) + "\n")
