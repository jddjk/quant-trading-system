"""Forward (out-of-sample) record of the conditional put-writing signal. Records signals only and places no orders.

    python -m qts.gmacro.forward [--dir DIR] [--macro] [--max-backfill N]

Each trading day after the US close, this module appends one row to `signals.csv`. The row holds the S&P 500
and VIX closes, the HAR forecast of next-month realised vol, the forecast variance risk premium
(VRP = VIX - forecast), and the gates for that close:

* `gate_vrp2`: write puts at this close only if the previous day's VRP forecast was above 2 vol points (the
  rule chosen in reports/gmacro/GMACRO.md).
* `gate_macro`: the previous day's hand-written macro prior for SPY was not bearish (needs `--macro`, which
  downloads the full macro data set; on failure the column stays empty).

Rows already in the file are never rewritten. The record therefore shows what the signal said on the day,
before any later data revision or refit. If the job missed days, up to `--max-backfill` of them are added
with `backfilled=1`.

From that frozen record, `books.csv` and `REPORT.md` re-run the synthetic cash-secured writer
(`options.putwrite`). Each book writes 1-month ATM S&P 500 puts every 21 trading days, counted from the first
recorded day, with IV = VIX x 0.90 and a 6% premium haircut (the calibration against the CBOE PutWrite
index). The books are: always write, write only under the VRP>2 gate, and write only under the macro gate.
The CBOE PutWrite index and the S&P 500 are recorded alongside for comparison.

The daily GitHub Actions job `forward-records` runs this into paper/forward/putwrite_vrp/. Local runs default to
~/QTS/forward/putwrite_vrp so they never touch the repository.
"""
from __future__ import annotations

import argparse
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from .options import bs_greeks, bs_price, har_forecast, putwrite

TICKERS = {"spx": "^SPX", "vix": "^VIX", "irx": "^IRX", "put_index": "^PUT"}
IV_MULT, SPREAD, ROLL_DAYS, TENOR_DAYS = 0.90, 0.06, 21, 30
VRP_MIN = 2.0
MIN_MACRO_COVERAGE = 0.75                       # share of the prior's signals that must have data
COLUMNS = ["date", "spx", "vix", "irx", "put_index", "har_forecast", "vrp_forecast", "vrp_prev", "gate_vrp2",
           "macro_prior", "macro_prior_prev", "gate_macro", "backfilled", "recorded_at"]
BOOKS = {"always": None, "VRP>2": "gate_vrp2", "macro prior not bearish": "gate_macro"}
DEFAULT_DIR = Path.home() / "QTS" / "forward" / "putwrite_vrp"


# --------------------------------------------------------------------------------------------- inputs
def fetch_market(start: str = "1990-01-01") -> pd.DataFrame:
    """Daily closes of the S&P 500, VIX, 13-week T-bill yield and CBOE PutWrite index (Yahoo)."""
    import yfinance as yf

    from .data import _despike
    last = None
    for i in range(3):
        try:
            d = yf.download(list(TICKERS.values()), start=start, auto_adjust=True, progress=False, threads=True)
            if d is not None and len(d):
                break
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(4 * (i + 1))
    else:
        raise RuntimeError(f"Yahoo download failed: {last}")
    c = d["Close"]
    c.index = pd.to_datetime(c.index).tz_localize(None).normalize()
    out = pd.DataFrame({k: c[t] for k, t in TICKERS.items()}).sort_index()
    for k in ("spx", "vix", "put_index"):
        out[k] = _despike(out[k], 0.25)
    return out


def macro_prior_spy() -> pd.Series:
    """Hand-written macro prior for SPY (mean of signed macro z-scores), point in time, on trading dates."""
    from .data import build
    from .learners import EM_EXTRA, PRIORS, asset_class
    from .signals import macro_signals
    Z = macro_signals(build())[1]
    rules = [(f, s) for f, s in PRIORS[asset_class("SPY")] + EM_EXTRA.get("SPY", []) if f in Z.columns]
    prior = sum(s * Z[f].fillna(0.0) for f, s in rules) / len(rules)
    cover = sum(Z[f].notna().astype(float) for f, _ in rules) / len(rules)
    if cover.iloc[-1] < MIN_MACRO_COVERAGE:
        print(f"[forward] macro prior: only {cover.iloc[-1]:.0%} of its signals have data today; not recorded")
    return prior.where(cover >= MIN_MACRO_COVERAGE)     # missing data must not pass for a neutral signal


def compute_signals(mkt: pd.DataFrame, macro: pd.Series | None = None) -> pd.DataFrame:
    """Signal values on every day where the S&P 500 and VIX both closed (causal: each row uses data <= that day)."""
    m = mkt.dropna(subset=["spx", "vix"]).copy()
    m["irx"] = m["irx"].ffill()
    m["put_index"] = m["put_index"].ffill(limit=3)
    har = har_forecast(m["spx"])
    m["har_forecast"] = har["forecast"]
    m["vrp_forecast"] = m["vix"] - m["har_forecast"]
    m["vrp_prev"] = m["vrp_forecast"].shift(1)
    m["gate_vrp2"] = np.where(m["vrp_prev"].notna(), (m["vrp_prev"] > VRP_MIN).astype(float), np.nan)
    if macro is not None:
        mp = macro.reindex(m.index.union(macro.index)).ffill().reindex(m.index)
        m["macro_prior"] = mp
        m["macro_prior_prev"] = mp.shift(1)
        m["gate_macro"] = np.where(m["macro_prior_prev"].notna(), (m["macro_prior_prev"] >= 0).astype(float), np.nan)
    else:
        m["macro_prior"] = m["macro_prior_prev"] = m["gate_macro"] = np.nan
    return m


# --------------------------------------------------------------------------------------------- ledger
def load_ledger(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=COLUMNS)
    led = pd.read_csv(path, parse_dates=["date"])
    return led.reindex(columns=COLUMNS)


def append_new(ledger: pd.DataFrame, sig: pd.DataFrame, max_backfill: int = 10,
               now: pd.Timestamp | None = None) -> tuple[pd.DataFrame, list]:
    """Rows for days after the last recorded one. Existing rows are left untouched. The latest day counts as live;
    any older missing days (at most `max_backfill`) are marked backfilled. The first run records only the latest day."""
    sig = sig.dropna(subset=["har_forecast", "vrp_prev"])
    if sig.empty:
        return ledger, []
    last = pd.Timestamp(ledger["date"].max()) if len(ledger) else None
    new = sig if last is None else sig.loc[sig.index > last]
    new = new.iloc[-1:] if last is None else new.iloc[-(max_backfill + 1):]
    if new.empty:
        return ledger, []
    stamp = (now or pd.Timestamp.now(tz="UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = new.reset_index(names="date").reindex(columns=COLUMNS)
    rows["backfilled"] = 0
    rows.loc[rows.index[:-1], "backfilled"] = 1
    rows["recorded_at"] = stamp
    parts = [p for p in (ledger, rows) if len(p)]
    out = pd.concat(parts, ignore_index=True) if len(parts) > 1 else rows
    return out, list(rows["date"].dt.date)


# --------------------------------------------------------------------------------------------- books
def run_books(ledger: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Daily NAV of each synthetic book over the recorded days, plus details of the open put per book."""
    led = ledger.set_index(pd.to_datetime(ledger["date"])).sort_index()
    start = led.index[0]
    rf = led["irx"].ffill() / 100
    navs, open_pos = {}, {}
    for name, col in BOOKS.items():
        if col is not None and led[col].isna().all():
            continue
        expo = None if col is None else led[col].fillna(0.0)
        pw = putwrite(led["spx"], led["vix"], rf, moneyness=1.0, iv_mult=IV_MULT, spread=SPREAD,
                      roll_days=ROLL_DAYS, tenor_days=TENOR_DAYS, exposure=expo, start=str(start.date()))
        navs[name] = pw["nav"]
        rolls = pw["written"].dropna()
        d0 = rolls.index[-1]
        S0, r0, v0 = float(led.at[d0, "spx"]), float(rf.at[d0]), float(led.at[d0, "vix"]) / 100 * IV_MULT
        open_pos[name] = dict(written=d0.date(), exposure=float(rolls.iloc[-1]), strike=round(S0, 2),
                              premium_pct=float(bs_price(S0, S0, TENOR_DAYS / 365, r0, v0, "p")) * (1 - SPREAD) / S0,
                              delta=float(bs_greeks(S0, S0, TENOR_DAYS / 365, r0, v0, "p")["delta"]),
                              rolls=int(len(rolls)), writes=int((rolls > 0).sum()))
    navs["S&P 500 (price)"] = led["spx"] / led["spx"].iloc[0]
    pi = led["put_index"].dropna()
    if len(pi):
        navs["CBOE PutWrite index"] = led["put_index"] / pi.iloc[0]
    books = pd.DataFrame(navs)
    books.index.name = "date"
    return books, open_pos


def book_stats(books: pd.DataFrame, rf_annual: pd.Series) -> pd.DataFrame:
    rows = []
    for c in books:
        v = books[c].dropna()
        x = v.pct_change().dropna()
        r = dict(book=c, days=len(v), total_return=v.iloc[-1] / v.iloc[0] - 1 if len(v) else np.nan,
                 max_drawdown=(v / v.cummax() - 1).min() if len(v) else np.nan)
        if len(x) >= 60:                                   # too few days for a meaningful Sharpe before that
            ex = x - (rf_annual.reindex(x.index).ffill() / 252).fillna(0)
            r.update(sharpe=ex.mean() / ex.std() * np.sqrt(252), vol=x.std() * np.sqrt(252))
        rows.append(r)
    return pd.DataFrame(rows)


def next_roll(n_days: int) -> int:
    """Trading days until the next scheduled roll (0 = the latest recorded day was a roll)."""
    return (-(n_days - 1)) % ROLL_DAYS


# --------------------------------------------------------------------------------------------- report
def _fmt(x, f="{:.2f}"):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f.format(x)


def write_report(out: Path, ledger: pd.DataFrame, books: pd.DataFrame, open_pos: dict) -> str:
    last = ledger.iloc[-1]
    rf = ledger.set_index(pd.to_datetime(ledger["date"]))["irx"] / 100
    st = book_stats(books, rf)
    n = len(ledger)
    k = next_roll(n)
    today_gate = "write" if last.gate_vrp2 == 1 else ("no write (T-bills)" if last.gate_vrp2 == 0 else "unknown")
    macro = ("not bearish" if last.gate_macro == 1 else "bearish" if last.gate_macro == 0 else "not recorded")
    L = [
        "# Forward record: conditional S&P 500 put writing\n",
        "Signals only. No orders are placed. Generated by `python -m qts.gmacro.forward` "
        "(daily GitHub Actions job `forward-records`). Method: reports/gmacro/GMACRO.md, section on options.\n",
        f"Recorded since **{pd.Timestamp(ledger['date'].iloc[0]).date()}** "
        f"({n} trading days, {int(ledger['backfilled'].fillna(0).sum())} backfilled). "
        f"Latest close **{pd.Timestamp(last.date).date()}**.\n",
        "## Latest signal\n",
        "| | value |", "|---|---|",
        f"| S&P 500 | {_fmt(last.spx)} |",
        f"| VIX | {_fmt(last.vix)} |",
        f"| HAR forecast of next-month realised vol | {_fmt(last.har_forecast)} |",
        f"| VRP forecast (VIX - forecast) | {_fmt(last.vrp_forecast)} |",
        f"| VRP gate for this close (previous day's VRP > {VRP_MIN:g}) | {today_gate} |",
        f"| Macro prior for SPY | {_fmt(last.macro_prior, '{:+.2f}')} ({macro}) |",
        f"| Next scheduled roll | {'this close' if k == 0 else f'in {k} trading day(s)'} |",
        "",
        "## Books since the start of the record\n",
        "| book | days | total return | max drawdown | Sharpe | vol |", "|---|---|---|---|---|---|",
    ]
    for _, r in st.iterrows():
        L.append(f"| {r.book} | {r.days} | {_fmt(r.total_return, '{:+.2%}')} | {_fmt(r.max_drawdown, '{:.2%}')} | "
                 f"{_fmt(r.get('sharpe', np.nan))} | {_fmt(r.get('vol', np.nan), '{:.1%}')} |")
    L += ["", "Sharpe and vol appear after 60 recorded days.\n", "## Current put per book\n",
          "| book | last roll | exposure | strike | premium (net, % of strike) | delta at writing | writes / rolls |",
          "|---|---|---|---|---|---|---|"]
    for name, p in open_pos.items():
        if p["exposure"] > 0:
            L.append(f"| {name} | {p['written']} | {p['exposure']:.0%} | {p['strike']:.2f} | "
                     f"{p['premium_pct']:.2%} | {p['delta']:.2f} | {p['writes']} / {p['rolls']} |")
        else:
            L.append(f"| {name} | {p['written']} | 0% (T-bills) | - | - | - | {p['writes']} / {p['rolls']} |")
    L += ["", f"Exposure 0% means that roll held T-bills. Puts are 1-month ATM, priced at IV = VIX x {IV_MULT:.2f} "
          f"with a {SPREAD:.0%} premium haircut, cash-secured, rolled every {ROLL_DAYS} trading days.\n"]
    text = "\n".join(L)
    (out / "REPORT.md").write_text(text, encoding="utf-8")
    return text


# --------------------------------------------------------------------------------------------- main
def record(out: Path, mkt: pd.DataFrame, macro: pd.Series | None, max_backfill: int = 10,
           now: pd.Timestamp | None = None) -> tuple[pd.DataFrame, list]:
    out.mkdir(parents=True, exist_ok=True)
    path = out / "signals.csv"
    ledger, added = append_new(load_ledger(path), compute_signals(mkt, macro), max_backfill, now)
    if added:
        ledger.to_csv(path, index=False, date_format="%Y-%m-%d", float_format="%.6g")
    if len(ledger):
        books, open_pos = run_books(ledger)
        books.to_csv(out / "books.csv", date_format="%Y-%m-%d", float_format="%.6f")
        write_report(out, ledger, books, open_pos)
    return ledger, added


def main(argv=None):
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", default=str(DEFAULT_DIR), help="output folder (default ~/QTS/forward/putwrite_vrp)")
    ap.add_argument("--macro", action="store_true", help="also record the macro-prior gate (downloads the macro data)")
    ap.add_argument("--max-backfill", type=int, default=10)
    a = ap.parse_args(argv)
    macro = None
    if a.macro:
        try:
            macro = macro_prior_spy()
        except Exception as e:  # noqa: BLE001 - the VRP record must not depend on the macro download
            print(f"[forward] macro prior unavailable: {e}")
    ledger, added = record(Path(a.dir), fetch_market(), macro, a.max_backfill)
    print(f"[forward] added {len(added)} row(s): {', '.join(map(str, added)) or 'none'}; total {len(ledger)}")
    if len(ledger):
        r = ledger.iloc[-1]
        print(f"[forward] {pd.Timestamp(r.date).date()} VIX {r.vix:.2f} HAR {r.har_forecast:.2f} "
              f"VRP {r.vrp_forecast:+.2f} gate_vrp2 {r.gate_vrp2} gate_macro {r.gate_macro}")


if __name__ == "__main__":
    main()
