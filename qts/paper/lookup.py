"""Read-only helpers for the dashboard / CLI: look up one ticker's rank, and size the model's portfolio for any amount.

Ticker lookup reads the latest daily preview (previews/<strategy>/latest.csv) or, failing that, the latest decision's
candidate list (paper/<strategy>/candidates.csv). Numbers mean:
  * rank          : position among the ~100 stocks the model covers (1 = most attractive)
  * P(top 20%)    : model probability the stock is among the best fifth over the next 20 trading days
  * P(bottom 20%) : ... among the worst fifth
  * E[20d excess] : expected 20-day return relative to the average stock in the list (not an absolute forecast)
  * likely range  : E +- 1.28 x the stock's own 20-day volatility (about an 80% band; a rough guide)
The model has no target prices: it ranks stocks relative to each other and rebalances weekly.

What-if sizing: weights do not depend on account size (the optimizer works in fractions of capital), so a bigger
account holds the same names with the same weights; only share counts and whole-share rounding change.
"""
from __future__ import annotations

import math

import pandas as pd

from ..config import PAPER_DIR, ROOT
from ..universe import TICKER_THEME


def ranking(strategy: str) -> tuple[pd.DataFrame | None, str]:
    p = ROOT / "previews" / strategy / "latest.csv"
    if p.exists():
        df = pd.read_csv(p).set_index("ticker")
        return df.rename(columns={"would_hold_weight": "weight"}), f"daily preview, {df['as_of_close'].iloc[0]} close"
    c = PAPER_DIR / strategy / "candidates.csv"
    if c.exists():
        df = pd.read_csv(c).set_index("ticker")
        return df.rename(columns={"target_weight": "weight"}), f"decision of {df['decision_date'].iloc[0]}"
    return None, "no ranking yet: run `qts preview` (or wait for the autopilot's daily step)"


def lookup(ticker: str, strategy: str = "v5_deep_100") -> dict:
    t = ticker.strip().upper()
    df, src = ranking(strategy)
    if df is None:
        return dict(ticker=t, found=False, why=src)
    if t not in df.index:
        why = ("not in the model's stock list (it only ranks the ~100 stocks in qts/universe.py), so it has no "
               "forecast and the system never buys it" if t not in TICKER_THEME else "no data for it on that day")
        return dict(ticker=t, found=False, why=why, source=src)
    r = df.loc[t]
    mu, sig = float(r["mu"]), float(r.get("sigma_h", float("nan")))
    out = dict(ticker=t, found=True, source=src, strategy=strategy, rank=int(r["rank"]), of=len(df),
               theme=TICKER_THEME.get(t, ""), p_top=float(r["p_top"]), p_bottom=float(r.get("p_bottom", float("nan"))),
               mu=mu, sigma_h=sig, low=mu - 1.28 * sig if math.isfinite(sig) else None,
               high=mu + 1.28 * sig if math.isfinite(sig) else None, cvar=float(r.get("cvar", float("nan"))),
               weight=float(r.get("weight", 0.0) or 0.0), signals=str(r.get("signals", "") or ""))
    for k in ("alpha", "G", "price", "entry_limit", "target_20d", "good_case_20d", "bad_case_20d", "expected_20d"):
        if k in r and pd.notna(r[k]):
            out[k] = float(r[k])
    for k in ("flow", "news", "news_n", "news_headline"):
        if k in r and pd.notna(r[k]):
            out[k] = r[k]
    w, pt, pb = out["weight"], out["p_top"], out["p_bottom"]
    if w > 0:
        out["verdict"] = f"selected: the model would hold {w:.1%} of the account"
    elif out["rank"] <= 40:
        out["verdict"] = "a candidate (top 40), but not picked: risk, correlation or costs outweighed its score"
    else:
        out["verdict"] = "not attractive to the model right now"
    out["lean"] = ("leans up vs other stocks" if pt - pb > 0.05 else
                   "leans down vs other stocks" if pb - pt > 0.05 else "no clear lean")
    return out


def what_if(capital: float, strategy: str = "v5_deep_100", prices: dict | None = None,
            fractional: bool = True, held: dict | None = None, reserve: float = 0.02) -> tuple[pd.DataFrame, dict]:
    """Holdings the model would target with `capital` USD (and the trades from `held` shares, if given)."""
    df, src = ranking(strategy)
    if df is None:
        raise ValueError(src)
    w = df["weight"].fillna(0.0)
    w = w[w > 0]
    if prices is None:
        from ..brokers.sync import last_prices
        prices = last_prices(sorted(set(w.index) | set(held or {})))
    inv = capital * (1 - reserve)
    rows = []
    for t, wt in w.sort_values(ascending=False).items():
        px = float(prices.get(t) or float("nan"))
        if t == "SHY":
            rows.append(dict(ticker=t, weight=wt, price=px, shares=0.0, value=0.0, note="kept as cash"))
            continue
        target = inv * wt
        q = target / px if px and math.isfinite(px) else 0.0
        q = q if fractional else math.floor(q)
        rows.append(dict(ticker=t, weight=wt, price=px, shares=round(q, 6), value=q * px,
                         note="" if q > 0 else "too small for one share"))
    for t, q in (held or {}).items():
        if t not in w.index and q > 0:
            rows.append(dict(ticker=t, weight=0.0, price=float(prices.get(t) or float("nan")), shares=0.0, value=0.0,
                             note="not wanted"))
    out = pd.DataFrame(rows)
    if held is not None and len(out):
        out["now"] = out["ticker"].map(lambda t: float((held or {}).get(t, 0.0)))
        out["trade"] = out["shares"] - out["now"]
    invested = float(out["value"].sum()) if len(out) else 0.0
    return out, dict(source=src, capital=capital, invested=invested, cash=capital - invested,
                     names=int((out["shares"] > 0).sum()) if len(out) else 0)
