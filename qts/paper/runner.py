"""Forward paper trading: one call per trading day (GitHub Actions cron).

* Uses the SAME Engine as the backtest, in "raw" price mode (real tradable
  prices, explicit dividends and splits).
* Decisions are made with data up to today's close and filled at the NEXT
  day's open, so the track record cannot contain look-ahead.
* Catches up automatically if runs were missed.
* State, ledger, trades and the report are plain files committed to git, so
  every number is auditable and time-stamped by the commit history.
"""
from __future__ import annotations

import json
from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from ..backtest.metrics import benchmarks, perf
from ..backtest.report import SERIES, equity_chart, fmt_stats
from ..config import CFG, MODELS_DIR, PAPER_DIR
from ..data.store import load_market_data
from ..engine import Context, Engine
from ..model.decile import DecileModel

STATE = PAPER_DIR / "state.json"
LEDGER = PAPER_DIR / "ledger.csv"
TRADES = PAPER_DIR / "trades.csv"
DECISIONS = PAPER_DIR / "decisions.jsonl"
MODEL_DIR = MODELS_DIR / "current"
RETRAIN_DAYS = 21


def _complete_dates(dates: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Drop today's bar if the US session hasn't closed yet (partial bar)."""
    ny = datetime.now(ZoneInfo("America/New_York"))
    if len(dates) and dates[-1].date() == ny.date() and (ny.hour, ny.minute) < (16, 20):
        return dates[:-1]
    return dates


class PaperModelProvider:
    def __init__(self, ctx: Context, meta: dict):
        self.ctx, self.meta = ctx, meta
        self.model = DecileModel.load(MODEL_DIR) if (MODEL_DIR / "booster.txt").exists() else None

    def __call__(self, date):
        pos = self.ctx.pos[date]
        last = self.meta.get("model_fit_pos_date")
        last_ts = pd.Timestamp(last) if last else None
        stale = (self.model is None or last_ts is None or last_ts not in self.ctx.pos
                 or pos - self.ctx.pos[last_ts] >= RETRAIN_DAYS)
        if stale:
            train_end = pos - CFG.horizon - 1 - CFG.embargo     # purged: labels fully observed by today
            print(f"[paper] retraining model through {self.ctx.dates[train_end].date()}")
            self.model = self.ctx.train_model(train_end)
            self.model.save(MODEL_DIR)
            self.meta["model_fit_pos_date"] = str(date.date())
            self.meta["model_train_end"] = self.model.train_end
        return self.model


def _jsonable(o):
    if isinstance(o, pd.DataFrame):
        return o.reset_index().to_dict(orient="records")
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, (pd.Timestamp,)):
        return str(o.date())
    return str(o)


def run(max_age_h: float = 0.0, _test_init_date: str | None = None) -> None:
    PAPER_DIR.mkdir(parents=True, exist_ok=True)
    md = load_market_data(max_age_h=max_age_h)
    ctx = Context.build(md)
    dates = _complete_dates(ctx.dates)
    saved = json.loads(STATE.read_text()) if STATE.exists() else {}
    meta = saved.get("meta", {})
    eng = Engine(ctx, PaperModelProvider(ctx, meta), mode="raw", state=saved.get("engine"))
    if not meta.get("start_date"):
        todo = dates[-1:] if _test_init_date is None else dates[dates >= _test_init_date]
        meta["start_date"] = str(todo[0].date())
        print(f"[paper] starting new paper account on {todo[0].date()} with ${CFG.nav0:,.0f}")
    else:
        last = pd.Timestamp(meta["last_processed"])
        todo = dates[dates > last]
    if len(todo) == 0:
        print("[paper] nothing new to process")
    for d in todo:
        info = eng.step(d)
        print(f"[paper] {d.date()} NAV ${eng.ledger[-1]['nav']:,.2f} regime={eng.ledger[-1]['regime']}"
              + (f" -> new targets ({info['reason']})" if info else ""))
        meta["last_processed"] = str(d.date())
    # persist
    if eng.ledger:
        new = pd.DataFrame(eng.ledger)
        new["date"] = pd.to_datetime(new["date"]).dt.date
        old = pd.read_csv(LEDGER) if LEDGER.exists() else pd.DataFrame()
        pd.concat([old, new.astype({"date": str})]).drop_duplicates("date", keep="last").to_csv(LEDGER, index=False)
    if eng.trades:
        t = pd.DataFrame(eng.trades)
        t["date"] = pd.to_datetime(t["date"]).dt.date.astype(str)
        t.to_csv(TRADES, mode="a", header=not TRADES.exists(), index=False)
    with DECISIONS.open("a") as f:
        for info in eng.decisions:
            f.write(json.dumps(info, default=_jsonable) + "\n")
    STATE.write_text(json.dumps(dict(meta=meta, engine=eng.state()), default=_jsonable, indent=1))
    write_report(md, ctx, eng, meta)


def write_report(md, ctx, eng: Engine, meta: dict) -> None:
    led = pd.read_csv(LEDGER, parse_dates=["date"]).set_index("date")
    start, end = led.index[0], led.index[-1]
    bm = benchmarks(md, start, end)
    navs = pd.concat([led["nav"] / CFG.nav0, bm], axis=1).rename(columns={"nav": "Strategy"}).ffill()
    rf = md.bonds.close["SHY"].pct_change().loc[start:end]
    stats = pd.DataFrame({k: perf(navs[k], rf) for k in navs}).T if len(navs) > 2 else pd.DataFrame()
    if len(navs) > 1:
        equity_chart(navs, led["regime"], PAPER_DIR / "equity.png", f"Live paper trading since {start.date()}",
                     log=False)
    close = eng._last_close(end)
    nav = eng.port.value(close)
    w = eng.port.weights(close, nav).sort_values(ascending=False)
    hold = "\n".join(f"| {t} | {eng.port.shares[t]:.3f} | ${close[t]:,.2f} | {v*100:.1f}% |" for t, v in w.items())
    last_dec = eng.decisions[-1] if eng.decisions else None
    reg = ctx.regime.loc[end]
    pend = eng.pending["targets"] if eng.pending else {}
    pend_s = ", ".join(f"{k} {v*100:.1f}%" for k, v in sorted(pend.items(), key=lambda x: -x[1])) or "none"
    days = len(led)
    ret = nav / CFG.nav0 - 1
    stats_md = fmt_stats(stats) if len(stats) else "_Needs at least 3 trading days._"
    md_text = f"""# Live paper-trading report

**Account start:** {meta['start_date']} with ${CFG.nav0:,.0f} (simulated) &nbsp;|&nbsp; **Last update:** {end.date()}
&nbsp;|&nbsp; **Trading days:** {days}

**NAV: ${nav:,.2f} ({ret*100:+.2f}%)** &nbsp; Cash ${eng.port.cash:,.2f}

Fills are simulated at the next day's official open with spread + impact costs, using
real (unadjusted) prices with dividends and splits applied. Nothing here was back-filled:
each row was produced by the scheduled run on that day (see the git history).

![equity](equity.png)

## Performance vs benchmarks (same period)

{stats_md}

> A meaningful verdict needs **at least 6-12 months** of data. Before that, differences are
> mostly noise (one-year Sharpe standard error is about 1.0).

## Current regime: **{reg.regime.upper()}**

* Triggers: {reg.why or "none"}
* VIX {reg.vix:.1f}, VIX/VIX3M {reg.term:.2f}, SPY vs 200d {reg.spy_200*100:+.1f}%,
  BOCPD short-run prob {reg.cp_prob:.2f}, shift (Mahalanobis^2) {reg.maha:.1f}
* Regime probabilities (display): bull {reg.p_bull:.2f} / transition {reg.p_transition:.2f} / shock {reg.p_shock:.2f}
* ACI alpha {eng.aci.alpha:.3f} (target {CFG.aci_target}), risk multiplier {eng.aci.risk_multiplier():.2f}
* Model trained through: {meta.get('model_train_end', 'n/a')}

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
{hold or "| (cash only) | | | |"}

## Orders queued for next open

{pend_s}
"""
    if last_dec is not None and "top" in last_dec and isinstance(last_dec["top"], pd.DataFrame):
        md_text += "\n## Top-10 model scores at last decision (" + last_dec["date"] + ")\n\n" + \
            "| Ticker | E[excess 20d] | CVaR 20% | Convexity G | Boosted alpha | P(decile 9-10) |\n|---|---|---|---|---|---|\n" + \
            "\n".join(f"| {t} | {r.mu*100:+.2f}% | {r.cvar*100:.2f}% | {r.G:.2f} | {r.alpha*100:+.2f}% | {r.p_top:.2f} |"
                      for t, r in last_dec["top"].iterrows()) + "\n"
    (PAPER_DIR / "REPORT.md").write_text(md_text)
    print(f"[paper] report written: NAV ${nav:,.2f} ({ret*100:+.2f}%)")
