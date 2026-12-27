"""Macro board and macro relationships for the dashboard (no Streamlit here, so it can be tested).

Data: FRED series (the global-macro study's list plus a few extras) and Yahoo daily closes, refreshed by a
background process (qts.gui.marketwatch) into <home>/.cache/marketwatch; until a refresh succeeds, the newest
copy of the research caches (fred_obs.pkl / market.pkl) is used, so the panel works offline. Market rows are
updated with the live quote (Yahoo, about 15 minutes delayed for some exchanges) by marketwatch's live snapshot.

INDICATORS: key -> (label, group, source, id, kind, transform, unit)
  source: fred | yf | derived;  kind: abs (changes in units, e.g. yield points) or pct (percent changes);
  transform: '' | yoy (12-month % change) | diff (1-period change) | scale:<k> (divide by k).
Relationships: co-movement uses each series on its own dates resampled to a common frequency; the predictive
check (indicator today vs the index's next H days) uses values only from their publication date (FRED lag).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ..config import CACHE_DIR
from ..gmacro.catalog import FRED as GM_FRED

CACHE = CACHE_DIR / "marketwatch"

# extra FRED series (id -> publication lag in days, description)
EXTRA_FRED: dict[str, tuple[int, str]] = {
    "BAMLH0A0HYM2": (1, "high-yield option-adjusted spread"), "BAMLC0A0CM": (1, "investment-grade OAS"),
    "WRMFNS": (8, "retail money market funds"), "MORTGAGE30US": (1, "30y mortgage rate"),
    "SOFR": (1, "SOFR"), "PCEPILFE": (35, "core PCE prices"), "JTSJOL": (40, "job openings (JOLTS)"),
    "INDPRO": (20, "industrial production"), "RSAFS": (20, "retail sales"), "DTWEXBGS": (7, "broad dollar index"),
}
EXTRA_YF = ["^NDX", "^RUT", "^FVX", "^TYX", "ETH-USD", "RSP", "HYG", "IEF", "SPY", "TLT", "GLD"]

G_RATES, G_INFL, G_CREDIT, G_LIQ, G_VOL = "Rates & curve", "Inflation", "Credit", "Liquidity & money", "Volatility"
G_FX, G_CMD, G_EQ, G_GROWTH, G_LAB, G_CRYPTO = ("Dollar & FX", "Commodities", "Equities", "Growth & leading",
                                                "Labour", "Crypto")
GROUPS = [G_EQ, G_RATES, G_INFL, G_CREDIT, G_LIQ, G_VOL, G_FX, G_CMD, G_GROWTH, G_LAB, G_CRYPTO]

INDICATORS: dict[str, tuple] = {
    # equities
    "^SPX": ("S&P 500", G_EQ, "yf", "^SPX", "pct", "", ""), "^NDX": ("Nasdaq-100", G_EQ, "yf", "^NDX", "pct", "", ""),
    "^RUT": ("Russell 2000", G_EQ, "yf", "^RUT", "pct", "", ""),
    "ES=F": ("S&P 500 futures", G_EQ, "yf", "ES=F", "pct", "", ""), "NQ=F": ("Nasdaq-100 futures", G_EQ, "yf", "NQ=F", "pct", "", ""),
    "rsp_spy": ("Equal-weight vs cap-weight S&P (RSP/SPY)", G_EQ, "derived", "", "pct", "", "ratio"),
    "^KS11": ("KOSPI", G_EQ, "yf", "^KS11", "pct", "", ""), "^N225": ("Nikkei 225", G_EQ, "yf", "^N225", "pct", "", ""),
    "^GDAXI": ("DAX", G_EQ, "yf", "^GDAXI", "pct", "", ""), "^FTSE": ("FTSE 100", G_EQ, "yf", "^FTSE", "pct", "", ""),
    "^HSI": ("Hang Seng", G_EQ, "yf", "^HSI", "pct", "", ""),
    "000001.SS": ("Shanghai composite", G_EQ, "yf", "000001.SS", "pct", "", ""),
    "buffett": ("US equities / GDP (Buffett indicator)", G_EQ, "derived", "", "abs", "", "x"),
    # rates
    "ZN=F": ("10-year Treasury note futures", G_RATES, "yf", "ZN=F", "pct", "", ""),
    "DFF": ("Fed funds", G_RATES, "fred", "DFF", "abs", "", "%"), "SOFR": ("SOFR", G_RATES, "fred", "SOFR", "abs", "", "%"),
    "DGS3MO": ("3m Treasury", G_RATES, "fred", "DGS3MO", "abs", "", "%"),
    "DGS2": ("2y Treasury", G_RATES, "fred", "DGS2", "abs", "", "%"),
    "^FVX": ("5y Treasury (live)", G_RATES, "yf", "^FVX", "abs", "", "%"),
    "DGS10": ("10y Treasury", G_RATES, "fred", "DGS10", "abs", "", "%"),
    "DGS30": ("30y Treasury", G_RATES, "fred", "DGS30", "abs", "", "%"),
    "^TNX": ("10y Treasury (live)", G_RATES, "yf", "^TNX", "abs", "", "%"),
    "^TYX": ("30y Treasury (live)", G_RATES, "yf", "^TYX", "abs", "", "%"),
    "T10Y2Y": ("10y - 2y curve", G_RATES, "fred", "T10Y2Y", "abs", "", "pts"),
    "T10Y3M": ("10y - 3m curve", G_RATES, "fred", "T10Y3M", "abs", "", "pts"),
    "DFII10": ("10y real yield (TIPS)", G_RATES, "fred", "DFII10", "abs", "", "%"),
    "MORTGAGE30US": ("30y mortgage rate", G_RATES, "fred", "MORTGAGE30US", "abs", "", "%"),
    # inflation
    "T10YIE": ("10y breakeven inflation", G_INFL, "fred", "T10YIE", "abs", "", "%"),
    "T5YIFR": ("5y5y forward inflation", G_INFL, "fred", "T5YIFR", "abs", "", "%"),
    "CPIAUCSL": ("CPI, year over year", G_INFL, "fred", "CPIAUCSL", "abs", "yoy", "%"),
    "CPILFESL": ("Core CPI, year over year", G_INFL, "fred", "CPILFESL", "abs", "yoy", "%"),
    "PCEPILFE": ("Core PCE, year over year", G_INFL, "fred", "PCEPILFE", "abs", "yoy", "%"),
    "PPIACO": ("PPI commodities, year over year", G_INFL, "fred", "PPIACO", "abs", "yoy", "%"),
    # credit
    "BAMLH0A0HYM2": ("High-yield spread (OAS)", G_CREDIT, "fred", "BAMLH0A0HYM2", "abs", "", "pts"),
    "BAMLC0A0CM": ("Investment-grade spread (OAS)", G_CREDIT, "fred", "BAMLC0A0CM", "abs", "", "pts"),
    "BAA10Y": ("Baa - 10y spread", G_CREDIT, "fred", "BAA10Y", "abs", "", "pts"),
    "hyg_ief": ("High-yield vs Treasuries (HYG/IEF)", G_CREDIT, "derived", "", "pct", "", "ratio"),
    # liquidity
    "net_liq": ("Net liquidity (Fed assets - TGA - reverse repo)", G_LIQ, "derived", "", "pct", "", "$B"),
    "WALCL": ("Fed total assets", G_LIQ, "fred", "WALCL", "pct", "scale:1000", "$B"),
    "WTREGEN": ("Treasury General Account", G_LIQ, "fred", "WTREGEN", "pct", "scale:1000", "$B"),
    "RRPONTSYD": ("Overnight reverse repo", G_LIQ, "fred", "RRPONTSYD", "abs", "", "$B"),
    "M2SL": ("M2, year over year", G_LIQ, "fred", "M2SL", "abs", "yoy", "%"),
    "WRMFNS": ("Retail money market funds", G_LIQ, "fred", "WRMFNS", "pct", "", "$B"),
    "NFCI": ("Chicago Fed financial conditions", G_LIQ, "fred", "NFCI", "abs", "", ""),
    "STLFSI4": ("St. Louis Fed financial stress", G_LIQ, "fred", "STLFSI4", "abs", "", ""),
    # volatility
    "^VIX": ("VIX", G_VOL, "yf", "^VIX", "abs", "", ""), "^VIX3M": ("3-month VIX", G_VOL, "yf", "^VIX3M", "abs", "", ""),
    "vix_term": ("VIX / VIX3M (above 1 = stress)", G_VOL, "derived", "", "abs", "", "ratio"),
    "^VVIX": ("Vol of VIX", G_VOL, "yf", "^VVIX", "abs", "", ""), "^VXN": ("Nasdaq-100 VIX", G_VOL, "yf", "^VXN", "abs", "", ""),
    "^MOVE": ("Treasury vol (MOVE)", G_VOL, "yf", "^MOVE", "abs", "", ""),
    "^SKEW": ("CBOE SKEW (tail-risk demand)", G_VOL, "yf", "^SKEW", "abs", "", ""),
    "^OVX": ("Oil VIX", G_VOL, "yf", "^OVX", "abs", "", ""),
    # FX
    "DX-Y.NYB": ("Dollar index (DXY)", G_FX, "yf", "DX-Y.NYB", "pct", "", ""),
    "DTWEXBGS": ("Broad trade-weighted dollar", G_FX, "fred", "DTWEXBGS", "pct", "", ""),
    "USDKRW=X": ("USD/KRW", G_FX, "yf", "USDKRW=X", "pct", "", ""), "USDJPY=X": ("USD/JPY", G_FX, "yf", "USDJPY=X", "pct", "", ""),
    "EURUSD=X": ("EUR/USD", G_FX, "yf", "EURUSD=X", "pct", "", ""), "USDCNY=X": ("USD/CNY", G_FX, "yf", "USDCNY=X", "pct", "", ""),
    "AUDJPY=X": ("AUD/JPY (carry)", G_FX, "yf", "AUDJPY=X", "pct", "", ""),
    # commodities
    "CL=F": ("WTI crude", G_CMD, "yf", "CL=F", "pct", "", "$"), "GC=F": ("Gold", G_CMD, "yf", "GC=F", "pct", "", "$"),
    "SI=F": ("Silver", G_CMD, "yf", "SI=F", "pct", "", "$"), "HG=F": ("Copper", G_CMD, "yf", "HG=F", "pct", "", "$"),
    "NG=F": ("Natural gas", G_CMD, "yf", "NG=F", "pct", "", "$"),
    "cu_au": ("Copper / gold (growth vs fear)", G_CMD, "derived", "", "pct", "", "ratio"),
    # growth
    "USALOLITOAASTSAM": ("OECD leading indicator, US", G_GROWTH, "fred", "USALOLITOAASTSAM", "abs", "", ""),
    "CFNAI": ("Chicago Fed activity index", G_GROWTH, "fred", "CFNAI", "abs", "", ""),
    "GACDFSA066MSFRBPHI": ("Philadelphia Fed manufacturing", G_GROWTH, "fred", "GACDFSA066MSFRBPHI", "abs", "", ""),
    "INDPRO": ("Industrial production, year over year", G_GROWTH, "fred", "INDPRO", "abs", "yoy", "%"),
    "RSAFS": ("Retail sales, year over year", G_GROWTH, "fred", "RSAFS", "abs", "yoy", "%"),
    "UMCSENT": ("Michigan consumer sentiment", G_GROWTH, "fred", "UMCSENT", "abs", "", ""),
    "PERMIT": ("Building permits", G_GROWTH, "fred", "PERMIT", "pct", "", "k"),
    "HOUST": ("Housing starts", G_GROWTH, "fred", "HOUST", "pct", "", "k"),
    "XTEXVA01KRM667S": ("Korea exports", G_GROWTH, "fred", "XTEXVA01KRM667S", "pct", "", ""),
    "XTEXVA01CNM667S": ("China exports", G_GROWTH, "fred", "XTEXVA01CNM667S", "pct", "", ""),
    # labour
    "UNRATE": ("Unemployment rate", G_LAB, "fred", "UNRATE", "abs", "", "%"),
    "SAHMREALTIME": ("Sahm rule (0.5 = recession signal)", G_LAB, "fred", "SAHMREALTIME", "abs", "", "pts"),
    "PAYEMS": ("Payrolls, monthly change", G_LAB, "fred", "PAYEMS", "abs", "diff", "k"),
    "ICSA": ("Initial jobless claims", G_LAB, "fred", "ICSA", "pct", "scale:1000", "k"),
    "JTSJOL": ("Job openings (JOLTS)", G_LAB, "fred", "JTSJOL", "pct", "", "k"),
    # crypto
    "BTC-USD": ("Bitcoin", G_CRYPTO, "yf", "BTC-USD", "pct", "", "$"), "ETH-USD": ("Ether", G_CRYPTO, "yf", "ETH-USD", "pct", "", "$"),
}

MARKET_SYMBOLS = sorted({v[3] for v in INDICATORS.values() if v[2] == "yf"} | set(EXTRA_YF) | {"HG=F", "GC=F"}
                        | {"^VIX", "^VIX3M"})
FRED_IDS = sorted(set(GM_FRED) | set(EXTRA_FRED))


def fred_lag(sid: str) -> int:
    return GM_FRED[sid][1] if sid in GM_FRED else EXTRA_FRED.get(sid, (30, ""))[0]


# --------------------------------------------------------------------------------------------- data
def _seeds(name: str) -> list[Path]:
    """Research caches that may hold an older copy (repo checkout, research worktree, home)."""
    repo = Path(__file__).resolve().parents[2]
    cands = [CACHE_DIR / "gmacro" / name, repo / ".cache" / "gmacro" / name,
             Path.home() / "QTS" / "research" / ".cache" / "gmacro" / name, Path.home() / "QTS" / ".cache" / "gmacro" / name]
    return sorted({p for p in cands if p.exists()}, key=lambda p: p.stat().st_mtime, reverse=True)


def load_fred() -> dict[str, pd.Series]:
    """FRED series on their observation dates: our cache over the newest research copy."""
    out: dict[str, pd.Series] = {}
    for p in reversed(_seeds("fred_obs.pkl")):
        try:
            out.update(pd.read_pickle(p))
        except Exception:
            pass
    p = CACHE / "fred.pkl"
    if p.exists():
        try:
            out.update(pd.read_pickle(p))
        except Exception:
            pass
    return out


def load_market() -> pd.DataFrame:
    """Daily closes of MARKET_SYMBOLS (columns), our cache first, research copy for anything missing."""
    frames = []
    p = CACHE / "market.pkl"
    if p.exists():
        try:
            frames.append(pd.read_pickle(p)["close"])
        except Exception:
            pass
    for s in _seeds("market.pkl")[:1]:
        try:
            frames.append(pd.read_pickle(s)["close"])
        except Exception:
            pass
    if not frames:
        return pd.DataFrame()
    out = frames[0]
    for f in frames[1:]:
        out = out.combine_first(f)
    return out.sort_index()


def with_live(close: pd.DataFrame, live: pd.DataFrame | None) -> pd.DataFrame:
    """Daily closes with the live snapshot's last row(s) put on top (same-date rows are replaced)."""
    if live is None or not len(live):
        return close
    lv = live.reindex(columns=[c for c in live.columns if c in close.columns or c in MARKET_SYMBOLS])
    out = close.combine_first(lv)
    out.update(lv)
    return out.sort_index()


def _tf(s: pd.Series, tf: str) -> pd.Series:
    s = s.dropna()
    if not tf or not len(s):
        return s
    if tf.startswith("scale:"):
        return s / float(tf.split(":")[1])
    step = pd.Series(s.index).diff().dt.days.median()
    per_year = 12 if step and step > 20 else 52 if step and step > 5 else 252
    if tf == "yoy":
        return (s / s.shift(per_year) - 1).dropna() * 100
    if tf == "diff":
        return s.diff().dropna()
    return s


def series(key: str, fred: dict, close: pd.DataFrame) -> pd.Series:
    """One indicator on its own dates (transform applied)."""
    lab, grp, src, sid, kind, tf, unit = INDICATORS[key]
    c = lambda t: close[t].dropna() if t in close else pd.Series(dtype=float)
    f = lambda t: fred.get(t, pd.Series(dtype=float)).dropna()
    if src == "yf":
        s = c(sid)
    elif src == "fred":
        s = f(sid)
    elif key == "vix_term":
        s = (c("^VIX") / c("^VIX3M")).dropna()
    elif key == "hyg_ief":
        s = (c("HYG") / c("IEF")).dropna()
    elif key == "rsp_spy":
        s = (c("RSP") / c("SPY")).dropna()
    elif key == "cu_au":
        s = (c("HG=F") / c("GC=F")).dropna() * 100
    elif key == "net_liq":
        w, t, r = f("WALCL") / 1e3, f("WTREGEN") / 1e3, f("RRPONTSYD")
        if not len(w):
            return pd.Series(dtype=float, name=key)
        idx = w.index.union(t.index).union(r.index)
        idx = idx[idx >= w.index[0]]
        s = (w.reindex(idx).ffill() - t.reindex(idx).ffill().fillna(0) - r.reindex(idx).ffill().fillna(0)).dropna()
        s = s[s.index.isin(w.index) | (s.index > w.index[-1])]
    elif key == "buffett":
        mv, gdp, spx = f("NCBEILQ027S"), f("GDP"), c("^SPX")
        if not len(mv) or not len(gdp) or not len(spx):
            return pd.Series(dtype=float, name=key)
        q = (mv / 1e3 / gdp.reindex(mv.index).ffill()).dropna()          # $M / $B -> ratio
        lastq = q.index[-1]
        ext = spx[spx.index > lastq]
        base = spx.asof(lastq + pd.offsets.QuarterEnd(0))
        tail = q.iloc[-1] * ext / base if len(ext) and base == base else pd.Series(dtype=float)
        s = pd.concat([q, tail])
    else:
        return pd.Series(dtype=float, name=key)
    return _tf(s, tf).rename(key)


def _chg(s: pd.Series, days: int, kind: str) -> float:
    if len(s) < 3:
        return np.nan
    step = pd.Series(s.index[-30:]).diff().dt.days.median()
    if step and step > days * 1.5 + 1:          # monthly series have no 1-day change
        return np.nan
    prev = s.asof(s.index[-1] - pd.Timedelta(days=days))
    if prev != prev:
        return np.nan
    v = s.iloc[-1]
    return (v / prev - 1) if kind == "pct" and prev else (v - prev)


def board(fred: dict, close: pd.DataFrame, keys: list[str] | None = None) -> pd.DataFrame:
    """One row per indicator: latest value, changes, where it sits in its history, a one-year sparkline."""
    rows = []
    for k in keys or INDICATORS:
        lab, grp, src, sid, kind, tf, unit = INDICATORS[k]
        s = series(k, fred, close)
        if not len(s):
            continue
        last = s.index[-1]
        h3 = s[s.index > last - pd.DateOffset(years=3)]
        h10 = s[s.index > last - pd.DateOffset(years=10)]
        sd = h3.std()
        yr = s[s.index > last - pd.DateOffset(years=1)]
        spark = yr.resample("W").last().dropna() if len(yr) > 60 else yr
        rows.append(dict(group=grp, key=k, indicator=lab, value=float(s.iloc[-1]), unit=unit, as_of=last,
                         d1=_chg(s, 1 if s.index[-1].weekday() else 3, kind), w1=_chg(s, 7, kind),
                         m1=_chg(s, 30, kind), y1=_chg(s, 365, kind),
                         z3y=float((s.iloc[-1] - h3.mean()) / sd) if sd and sd == sd else np.nan,
                         pct10y=float((h10 <= s.iloc[-1]).mean()) if len(h10) > 10 else np.nan,
                         spark=[float(x) for x in spark.values], kind=kind, source=src))
    return pd.DataFrame(rows)


def fmt_value(v: float, unit: str) -> str:
    if v != v:
        return ""
    if unit in ("%", "pts"):
        return f"{v:.2f}{'%' if unit == '%' else ''}"
    if unit == "$B":
        return f"${v:,.0f}B"
    if unit == "k":
        return f"{v:,.0f}k"
    if unit in ("ratio", "x"):
        return f"{v:.3f}"
    return f"{v:,.2f}" if abs(v) < 1e5 else f"{v:,.0f}"


def fmt_change(v: float, kind: str, unit: str = "") -> str:
    if v is None or v != v:
        return ""
    if kind == "pct":
        return f"{v:+.2%}"
    if unit in ("%", "pts"):
        return f"{v * 100:+.0f}bp"
    return f"{v:+,.2f}"


# --------------------------------------------------------------------------------------------- relationships
FREQS = {"daily": "B", "weekly": "W-FRI", "monthly": "ME"}


def frame(keys: list[str], fred: dict, close: pd.DataFrame, freq: str = "weekly", years: float = 10) -> pd.DataFrame:
    """Selected indicators on a common calendar (last value of each period; slower series carried forward)."""
    cols = {}
    for k in keys:
        s = series(k, fred, close)
        if len(s):
            cols[k] = s.resample(FREQS[freq]).last()
    if not cols:
        return pd.DataFrame()
    df = pd.DataFrame(cols).sort_index()
    lim = {"daily": 70, "weekly": 14, "monthly": 3}[freq]
    df = df.ffill(limit=lim)
    if years:
        df = df[df.index > df.index[-1] - pd.DateOffset(years=int(years), days=int((years % 1) * 365))]
    return df.dropna(how="all")


def transform(df: pd.DataFrame, how: str, freq: str = "weekly") -> pd.DataFrame:
    """'level', 'change' (percent change for price-like series, difference otherwise) or 'z-score' (3-year)."""
    if how == "level":
        return df
    if how == "change":
        out = {}
        for k in df:
            kind = INDICATORS.get(k, ("", "", "", "", "abs"))[4]
            s = df[k]
            out[k] = np.log(s.where(s > 0)).diff() if kind == "pct" else s.diff()
        return pd.DataFrame(out).replace([np.inf, -np.inf], np.nan)
    n = {"daily": 756, "weekly": 156, "monthly": 36}[freq]
    return (df - df.rolling(n, min_periods=n // 3).mean()) / df.rolling(n, min_periods=n // 3).std()


def corr(df: pd.DataFrame, method: str = "pearson", min_periods: int = 20) -> pd.DataFrame:
    return df.corr(method=method, min_periods=min_periods)


def rolling_corr(x: pd.Series, y: pd.Series, window: int) -> pd.Series:
    d = pd.concat([x, y], axis=1).dropna()
    return d.iloc[:, 0].rolling(window, min_periods=window // 2).corr(d.iloc[:, 1])


def lead_lag(x: pd.Series, y: pd.Series, max_lag: int = 12) -> pd.DataFrame:
    """corr(x shifted by k, y): k > 0 means x moves first (x leads y by k periods)."""
    rows = []
    for k in range(-max_lag, max_lag + 1):
        d = pd.concat([x.shift(k), y], axis=1).dropna()
        rows.append(dict(lag=k, corr=d.iloc[:, 0].corr(d.iloc[:, 1]) if len(d) > 10 else np.nan, n=len(d)))
    return pd.DataFrame(rows)


def pit_daily(key: str, fred: dict, close: pd.DataFrame, dates: pd.DatetimeIndex) -> pd.Series:
    """Indicator as known on each trading day (FRED values only from their publication date)."""
    lab, grp, src, sid, kind, tf, unit = INDICATORS[key]
    s = series(key, fred, close)
    if not len(s):
        return pd.Series(np.nan, index=dates, name=key)
    lag = fred_lag(sid) if src == "fred" else (max(fred_lag(x) for x in ("WALCL", "WTREGEN")) if key == "net_liq"
                                               else fred_lag("NCBEILQ027S") if key == "buffett" else 0)
    s = s.copy()
    if key == "buffett":                         # the daily extension uses the index only: no lag on that part
        q_end = fred.get("NCBEILQ027S", pd.Series(dtype=float)).dropna()
        qi = s.index.isin(q_end.index)
        s.index = s.index.where(~qi, s.index + pd.Timedelta(days=lag))
    elif lag:
        s.index = s.index + pd.Timedelta(days=lag)
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s.reindex(s.index.union(dates)).ffill().reindex(dates).rename(key)


def predictive(keys: list[str], fred: dict, close: pd.DataFrame, target: str = "^SPX", h: int = 21,
               how: str = "z-score", years: float = 15) -> pd.DataFrame:
    """Does the indicator, as known on the day, line up with the target's next h trading days?

    how: 'z-score' (level vs its own 3-year history) or '3-month change'. Correlation over the window, a t-stat
    that counts only n / h independent observations, and the mean forward return in the indicator's top and
    bottom fifth."""
    px = close[target].dropna()
    px = px[px.index > px.index[-1] - pd.DateOffset(years=int(years))]
    dates = px.index
    fwd = np.log(px.shift(-h) / px)
    rows = []
    for k in keys:
        x = pit_daily(k, fred, close, dates)
        if how == "z-score":
            x = (x - x.rolling(756, min_periods=250).mean()) / x.rolling(756, min_periods=250).std()
        else:
            kind = INDICATORS[k][4]
            x = np.log(x.where(x > 0) / x.shift(63).where(x.shift(63) > 0)) if kind == "pct" else x - x.shift(63)
        d = pd.concat([x.rename("x"), fwd.rename("y")], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
        if len(d) < 250 or d["x"].std() == 0:
            continue
        r = d["x"].corr(d["y"])
        n_eff = len(d) / h
        t = r * np.sqrt(max(n_eff - 2, 1) / max(1 - r * r, 1e-9))
        q = pd.qcut(d["x"].rank(method="first"), 5, labels=False)
        top, bot = d["y"][q == 4].mean(), d["y"][q == 0].mean()
        rows.append(dict(key=k, indicator=INDICATORS[k][0], group=INDICATORS[k][1], corr=r, t=t, n=len(d),
                         top_fifth=np.expm1(top), bottom_fifth=np.expm1(bot), spread=np.expm1(top) - np.expm1(bot),
                         now=float(x.dropna().iloc[-1]) if x.notna().any() else np.nan))
    return pd.DataFrame(rows).sort_values("corr", key=lambda s: -s.abs()) if rows else pd.DataFrame()


def conditional(key: str, fred: dict, close: pd.DataFrame, target: str = "^SPX", h: int = 21, bins: int = 5,
                how: str = "z-score", years: float = 15) -> pd.DataFrame:
    """Mean and spread of the target's next-h-day return by fifth of the indicator (as known on the day)."""
    px = close[target].dropna()
    px = px[px.index > px.index[-1] - pd.DateOffset(years=int(years))]
    x = pit_daily(key, fred, close, px.index)
    if how == "z-score":
        x = (x - x.rolling(756, min_periods=250).mean()) / x.rolling(756, min_periods=250).std()
    else:
        kind = INDICATORS[key][4]
        x = np.log(x / x.shift(63)) if kind == "pct" else x - x.shift(63)
    y = px.shift(-h) / px - 1
    d = pd.concat([x.rename("x"), y.rename("y")], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
    if len(d) < 100:
        return pd.DataFrame()
    d["bin"] = pd.qcut(d["x"].rank(method="first"), bins, labels=False) + 1
    g = d.groupby("bin")
    out = pd.DataFrame({"from": g["x"].min(), "to": g["x"].max(), "mean": g["y"].mean(), "median": g["y"].median(),
                        "hit": g["y"].apply(lambda s: (s > 0).mean()), "n": g.size()}).reset_index()
    cur = x.dropna()
    out["now"] = out.apply(lambda r: bool(len(cur) and r["from"] <= cur.iloc[-1] <= r["to"]), axis=1)
    return out
