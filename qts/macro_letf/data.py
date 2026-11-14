"""Data for the macro / leveraged-ETF rotation study.

Sleeves: one asset class each, traded through a leveraged ETF (the "product"), with a 1x underlying used for
signals and to rebuild the product's history before it existed:

    r_product(t) = L * r_underlying(t) - (L - 1) * rf(t) - drag
where rf is the 13-week T-bill and `drag` (fees + swap spread) is calibrated per product on the period where the
real product exists with that leverage. Daily-reset decay (volatility drag) is reproduced exactly, because the
rebuild compounds daily like the fund does.

Macro series come from FRED and are shifted by their publication delay (ALFRED-style vintages are not used, so
small revisions remain; delays are chosen conservatively).
"""
from __future__ import annotations

import io
import os
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd
import requests

from ..config import CACHE_DIR

START = "1998-01-01"


@dataclass(frozen=True)
class Sleeve:
    name: str
    underlying: str
    product: str
    leverage: float
    note: str = ""


SLEEVES = [
    Sleeve("nasdaq100", "QQQ", "TQQQ", 3, "Nasdaq-100"),
    Sleeve("sp500", "SPY", "UPRO", 3, "S&P 500"),
    Sleeve("semis", "SOXX", "SOXL", 3, "semiconductors (SOXL tracks the same ICE index as SOXX since 2021)"),
    Sleeve("small_caps", "IWM", "TNA", 3, "Russell 2000"),
    Sleeve("financials", "XLF", "FAS", 3, "financials"),
    Sleeve("healthcare", "XLV", "CURE", 3, "health care"),
    Sleeve("energy", "XLE", "ERX", 2, "energy (ERX has been 2x since 2020)"),
    Sleeve("emerging", "EEM", "EDC", 3, "emerging markets"),
    Sleeve("real_estate", "IYR", "DRN", 3, "US REITs"),
    Sleeve("long_treasury", "TLT", "TMF", 3, "20+ year Treasuries"),
    Sleeve("gold", "GLD", "UGL", 2, "gold bullion"),
    Sleeve("gold_miners", "GDX", "NUGT", 2, "gold miners (NUGT has been 2x since 2020; GDXU is a 3x ETN)"),
]
INVERSE = {"nasdaq100": ("SQQQ", -3), "semis": ("SOXS", -3), "sp500": ("SPXU", -3), "gold_miners": ("DUST", -2),
           "long_treasury": ("TMV", -3), "real_estate": ("DRV", -3)}
CASH = "SHY"
MARKET = ["^IRX", "^VIX", "DX-Y.NYB", "HG=F", "GC=F", "CL=F"]

# FRED id -> (publication delay in days after the observation date, frequency note)
MACRO = {
    "T10Y3M": 1, "T10Y2Y": 1, "DGS10": 1, "DGS2": 1, "DFII10": 1, "T10YIE": 1, "DFF": 1,
    "BAA10Y": 1,          # (ICE high-yield spread is only on FRED since 2023)
    "ICSA": 5,            # weekly claims, week ending Saturday, published the next Thursday
    "NFCI": 5,            # weekly, week ending Friday, published the next Wednesday
    "UNRATE": 37,         # monthly, dated the 1st, published ~first Friday of the next month
    "CPIAUCSL": 45,       # monthly, ~mid next month
    "INDPRO": 47,         # monthly, ~mid next month
    "PERMIT": 50,         # building permits, ~ 3rd week of next month
}


def _cache(name):
    d = CACHE_DIR / "macro_letf"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{name}.pkl"


def _fresh(p, max_age_h):
    return p.exists() and (time.time() - p.stat().st_mtime) < max_age_h * 3600


def prices(max_age_h: float = 12.0) -> pd.DataFrame:
    """Adjusted daily closes of underlyings, products (incl. inverse), cash and market series."""
    p = _cache("prices")
    if _fresh(p, max_age_h) or (os.environ.get("QTS_OFFLINE") and p.exists()):
        return pd.read_pickle(p)
    import yfinance as yf
    tick = sorted({s.underlying for s in SLEEVES} | {s.product for s in SLEEVES} | {t for t, _ in INVERSE.values()}
                  | {CASH, "GDXU"} | set(MARKET))
    d = yf.download(tick, start=START, auto_adjust=True, progress=False, threads=True)["Close"]
    d = d.sort_index()
    d.to_pickle(p)
    return d


def macro(max_age_h: float = 24.0) -> pd.DataFrame:
    """FRED series, each shifted by its publication delay and forward-filled onto calendar days."""
    p = _cache("macro")
    if _fresh(p, max_age_h) or (os.environ.get("QTS_OFFLINE") and p.exists()):
        return pd.read_pickle(p)
    out = {}
    for sid, lag in MACRO.items():
        try:
            r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", timeout=30)
            r.raise_for_status()
            s = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True, na_values=".").iloc[:, 0].astype(float)
            s.index = s.index + pd.Timedelta(days=lag)          # when the value was actually known
            out[sid] = s.dropna()
        except Exception as e:
            print(f"[macro] {sid} unavailable: {e}")
    m = pd.DataFrame(out).sort_index()
    m = m.reindex(pd.date_range(m.index.min(), pd.Timestamp.today().normalize())).ffill()
    m.to_pickle(p)
    return m


def calibrate(px: pd.DataFrame, rf: pd.Series, und: str, prod: str, L: float, years: float = 3.0) -> dict:
    """Annual drag for the rebuild, fitted on the last `years` of the real product (same leverage regime)."""
    if prod not in px or px[prod].dropna().empty:
        return dict(drag=0.01, n=0)
    ru, rp = px[und].pct_change(), px[prod].pct_change()
    df = pd.concat([ru, rp, rf], axis=1, keys=["u", "p", "rf"]).dropna()
    df = df[df.index >= df.index[-1] - pd.Timedelta(days=int(365 * years))]
    if len(df) < 100:
        return dict(drag=0.01, n=len(df))
    resid = df.p - (L * df.u - (L - 1) * df.rf)
    drag = float(-resid.mean() * 252)
    synth = L * df.u - (L - 1) * df.rf - drag / 252
    te = float((df.p - synth).std() * np.sqrt(252))
    corr = float(np.corrcoef(df.p, synth)[0, 1])
    return dict(drag=drag, tracking_error=te, corr=corr, n=len(df))


def build(max_age_h: float = 12.0) -> dict:
    """Returns dict(und=underlying closes, prod=rebuilt product closes, rf=daily T-bill rate, calib=..., macro=..)."""
    px = prices(max_age_h)
    px = px[px.index.dayofweek < 5]
    rf = (px["^IRX"].ffill() / 100 / 252).reindex(px.index).ffill().fillna(0.0)
    und = pd.DataFrame({s.name: px[s.underlying] for s in SLEEVES}).ffill(limit=3)
    prod, calib = {}, {}
    for s in SLEEVES:
        c = calibrate(px, rf, s.underlying, s.product, s.leverage)
        calib[s.name] = dict(product=s.product, leverage=s.leverage, **c)
        r = s.leverage * und[s.name].pct_change() - (s.leverage - 1) * rf - c["drag"] / 252
        r = r.where(und[s.name].pct_change().notna())
        prod[s.name] = (1 + r.fillna(0)).cumprod().where(und[s.name].notna())
    inv = {}
    for name, (t, L) in INVERSE.items():
        u = und[name].pct_change()
        r = L * u - (L - 1) * rf - 0.012 / 252          # inverse funds also pay ~1% fees + financing
        inv[name] = (1 + r.fillna(0)).cumprod().where(und[name].notna())
    cash = px[CASH].ffill()
    cash = cash.fillna((1 + rf).cumprod() * 0 + np.nan)
    rf_curve = (1 + rf).cumprod()
    cash = cash.combine_first(rf_curve / rf_curve.loc[cash.first_valid_index()] * cash.dropna().iloc[0])
    return dict(px=px, und=und, prod=pd.DataFrame(prod), inv=pd.DataFrame(inv), rf=rf, cash=cash, calib=calib,
                macro=macro(max_age_h * 2).reindex(px.index, method="ffill"))
