"""Broker fees and user settings shared by the dashboard, paper reports and live trading.

settings.json (in the data folder) holds:
  commission_rate : broker commission per trade (fraction of the traded amount). Toss's standard US rate is
                    0.25% (0.1% during promotions); `qts broker status` reads your account's actual rate from
                    Toss (/api/v1/commissions) and stores it here.
  news_weight     : multiplier on the news effect (0 = ignore news, 1 = default, 2 = twice as strong).
  news_watch      : react to fresh news between weekly decisions (true/false), see qts/newswatch.py.
  news_stream     : also use Alpaca's real-time news push (needs APCA_API_KEY_ID / APCA_API_SECRET_KEY).
The simulations (paper accounts, backtests) fill orders with spread + market-impact costs but, being modelled on a
zero-commission broker, no commission. `after_fees()` deducts the commission from a simulated record.
"""
from __future__ import annotations

import json

import pandas as pd

from .config import ROOT

DEFAULTS = dict(commission_rate=0.0025, news_weight=1.0, news_watch=False, news_stream=True, news_watch_every_min=15,
                news_min_score=0.5, news_cut=0.5, news_buy_weight=0.03,
                intraday_monitor=False, breaker_pct=0.0,
                intel_enabled=False, intel_ai=True, intel_ai_max=15, intel_ai_model="claude-opus-5-5",
                hourly_refresh=True, stock_screen_monthly=True,
                dashboard_account="", watchlist=[], chart_interval="D")


def settings() -> dict:
    p = ROOT / "settings.json"
    s = dict(DEFAULTS)
    if p.exists():
        try:
            s.update(json.loads(p.read_text()))
        except Exception:
            pass
    return s


def save_settings(**kw) -> dict:
    s = settings()
    s.update({k: v for k, v in kw.items() if v is not None})
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "settings.json").write_text(json.dumps(s, indent=1))
    return s


def after_fees(nav: pd.Series, trades: pd.DataFrame | None, rate: float | None = None) -> pd.Series:
    """NAV with a per-trade commission deducted (compounded): nav_t * prod_{s<=t} (1 - fee_s / nav_s)."""
    rate = settings()["commission_rate"] if rate is None else rate
    if trades is None or not len(trades) or rate <= 0:
        return nav.copy()
    tr = trades[trades["side"].isin(["BUY", "SELL"])].copy()
    tr["date"] = pd.to_datetime(tr["date"])
    fee = (tr["shares"].abs() * tr["price"]).groupby(tr["date"]).sum() * rate
    idx = pd.to_datetime(nav.index)
    f = fee.reindex(idx).fillna(0.0).values
    factor = (1 - f / nav.values).cumprod()
    return pd.Series(nav.values * factor, index=nav.index)
