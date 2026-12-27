"""Market-wide breadth, volume, money-flow proxies and futures positioning, plus the background refresher for
these and the macro board (no Streamlit here, so it can be tested).

    python -m qts.gui.marketwatch --refresh [constituents daily live macro_market fred cftc vix_futures]   # what the dashboard runs
    python -m qts.gui.marketwatch --status

Data (all free, no keys), cached in <home>/.cache/marketwatch:
* S&P 500 members and weights: State Street's daily SPY holdings; sectors from the 11 sector SPDRs' holdings.
* Daily prices and volume (2 years) of the members and of FLOW_ETFS (Yahoo); a live snapshot during the US
  session (today's bar so far, refreshed every few minutes while the dashboard tab is open).
* CFTC Traders in Financial Futures (weekly, Tuesday positions published Friday): asset managers, leveraged
  funds (hedge funds / CTAs) and dealers, in index, Treasury, VIX, currency and bitcoin futures.
* The macro board's FRED series and Yahoo closes (qts.gui.macro).
* VIX futures settlements per contract from Cboe (qts.gui.volstress).
"Flows" for US stocks are proxies: true ETF creation/redemption and investor-type flows are not free. Signed
dollar volume (up days minus down days), Chaikin money flow, relative volume and the leveraged long-vs-short
volume split show where trading is concentrated, not who is buying.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import CACHE_DIR

CACHE = CACHE_DIR / "marketwatch"
LOCK = CACHE / "_worker.json"
STATUS = CACHE / "status.json"

SECTOR_ETFS = {"XLK": "Technology", "XLF": "Financials", "XLV": "Health Care", "XLY": "Consumer Discretionary",
               "XLP": "Consumer Staples", "XLE": "Energy", "XLI": "Industrials", "XLB": "Materials",
               "XLU": "Utilities", "XLRE": "Real Estate", "XLC": "Communication Services"}
FLOW_ETFS: dict[str, list[str]] = {
    "US equity": ["SPY", "QQQ", "IWM", "DIA", "RSP", "MDY"],
    "Sectors": list(SECTOR_ETFS) + ["SMH", "XBI", "KRE", "ITB"],
    "Bonds": ["BIL", "SHY", "IEF", "TLT", "TIP", "LQD", "HYG", "JNK", "EMB"],
    "Global": ["EFA", "EEM", "EWJ", "EWY", "FXI", "EWZ", "INDA", "EWG"],
    "Commodities & FX": ["GLD", "SLV", "USO", "DBC", "UUP", "FXY"],
    "Crypto & themes": ["IBIT", "ETHA", "ARKK", "TAN", "URA"],
    "Leveraged (retail)": ["TQQQ", "SQQQ", "SOXL", "SOXS", "UPRO", "SPXU", "TNA", "TZA", "NVDL", "TSLL"],
}
LEV_PAIRS = [("TQQQ", "SQQQ"), ("SOXL", "SOXS"), ("UPRO", "SPXU"), ("TNA", "TZA")]
ALL_ETFS = sorted({t for v in FLOW_ETFS.values() for t in v})

CFTC_URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
CFTC_MARKETS = {"13874+": "S&P 500 (all sizes)", "20974+": "Nasdaq-100 (all sizes)", "239742": "Russell 2000 e-mini",
                "042601": "2-year Treasury note", "043602": "10-year Treasury note", "020601": "Treasury bond",
                "1170E1": "VIX futures", "098662": "US dollar index", "097741": "Japanese yen", "099741": "Euro",
                "133741": "Bitcoin (CME)", "244042": "MSCI emerging markets"}
CFTC_GROUPS = {"asset_mgr": "Asset managers", "lev_money": "Leveraged funds", "dealer": "Dealers"}

TTL = {"constituents": 7 * 86400, "daily": 12 * 3600, "macro_market": 12 * 3600, "fred": 12 * 3600,
       "cftc": 24 * 3600, "vix_futures": 6 * 3600, "live": 300}


# --------------------------------------------------------------------------------------------- refresh
def _read(name: str, default=None):
    p = CACHE / name
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text()) if name.endswith(".json") else pd.read_pickle(p)
    except Exception:
        return default


def _status() -> dict:
    return _read("status.json", {}) or {}


def _set_status(part: str, **kw):
    s = _status()
    s.setdefault(part, {}).update(kw)
    CACHE.mkdir(parents=True, exist_ok=True)
    STATUS.write_text(json.dumps(s, indent=1, default=str))


def us_session(now: pd.Timestamp | None = None) -> tuple[bool, float]:
    """(is the US cash session open now, share of the session elapsed)."""
    now = now or pd.Timestamp.now(tz="America/New_York")
    if now.weekday() >= 5:
        return False, 1.0
    o = now.normalize() + pd.Timedelta(hours=9, minutes=30)
    c = now.normalize() + pd.Timedelta(hours=16)
    if now < o or now > c:
        return False, 1.0
    return True, float(np.clip((now - o) / (c - o), 0.02, 1.0))


def due(parts=None, now: float | None = None) -> list[str]:
    """Parts whose cache is older than its TTL (and whose last attempt was not a moment ago)."""
    now = now or time.time()
    st = _status()
    if worker_alive():
        return []
    out = []
    open_, _ = us_session()
    for p in parts or list(TTL):
        ttl = TTL[p] if (p != "live" or open_) else 2 * 3600
        s = st.get(p, {})
        ok, att = float(s.get("ok_ts", 0)), float(s.get("attempt_ts", 0))
        failed = s.get("error") or s.get("running") or not ok          # error, interrupted, or never worked
        retry = min(ttl, 1800) if failed else ttl
        if now - ok > ttl and now - att > min(retry, 120 if p == "live" else retry):
            out.append(p)
    return out


def worker_alive() -> bool:
    info = _read("_worker.json", None)
    if not info:
        return False
    try:
        import psutil
        p = psutil.Process(int(info["pid"]))
        return p.is_running() and "marketwatch" in " ".join(p.cmdline())
    except Exception:
        return False


def ensure(parts=None) -> list[str]:
    """Start the background refresher for stale parts (one process at a time). Returns the parts being refreshed."""
    if worker_alive():
        return list((_read("_worker.json", {}) or {}).get("parts", []))
    d = due(parts)
    if not d:
        return []
    if "daily" in d and not constituents():
        d = ["constituents"] + [x for x in d if x != "constituents"]
    CACHE.mkdir(parents=True, exist_ok=True)
    flags = 0
    if os.name == "nt":
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    env = {**os.environ, "QTS_THREADS": "2"}
    log = open(CACHE / "_worker.log", "a", encoding="utf-8")
    p = subprocess.Popen([sys.executable, "-m", "qts.gui.marketwatch", "--refresh", *d], stdout=log, stderr=log,
                         creationflags=flags, env=env, cwd=str(Path(__file__).resolve().parents[2]))
    LOCK.write_text(json.dumps(dict(pid=p.pid, parts=d, started=time.time())))
    return d


def refresh(parts: list[str]) -> None:
    order = ["constituents", "live", "daily", "macro_market", "vix_futures", "cftc", "fred"]
    for part in sorted(parts, key=lambda x: order.index(x) if x in order else 99):
        _set_status(part, attempt_ts=time.time(), running=True)
        t0 = time.time()
        try:
            {"constituents": _fetch_constituents, "daily": _fetch_daily, "live": _fetch_live,
             "macro_market": _fetch_macro_market, "fred": _fetch_fred, "cftc": _fetch_cftc,
             "vix_futures": _fetch_vix_futures}[part]()
            _set_status(part, ok_ts=time.time(), error=None, running=False, secs=round(time.time() - t0, 1))
            print(f"[marketwatch] {part} ok in {time.time() - t0:.0f}s", flush=True)
        except Exception as e:  # noqa: BLE001 - one source down must not stop the others
            _set_status(part, error=f"{type(e).__name__}: {e}"[:300], running=False)
            print(f"[marketwatch] {part} failed: {e}", flush=True)


def _dump(name: str, obj) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / (name + ".tmp")
    if name.endswith(".json"):
        tmp.write_text(json.dumps(obj))
    else:
        pd.to_pickle(obj, tmp)
    os.replace(tmp, CACHE / name)


def _fetch_constituents() -> None:
    from . import funds as FU
    spy = FU._ssga("SPY")
    if not spy or not spy.get("holdings"):
        raise RuntimeError("State Street SPY holdings unavailable")
    sec = {}
    for etf, name in SECTOR_ETFS.items():
        try:
            for h in (FU._ssga(etf) or {}).get("holdings", []):
                sec[h["ticker"]] = name
        except Exception:
            pass
        time.sleep(0.5)
    rows = [dict(ticker=h["ticker"], name=h["name"], weight=h["weight"], sector=sec.get(h["ticker"], "Other"))
            for h in spy["holdings"]]
    _dump("constituents.json", dict(as_of=spy.get("as_of", ""), rows=rows))


def _download(tickers, **kw) -> dict:
    import yfinance as yf
    last = None
    for i in range(3):
        try:
            d = yf.download(list(tickers), auto_adjust=True, progress=False, threads=True, group_by="column", **kw)
            if d is not None and len(d):
                d.index = pd.to_datetime(d.index).tz_localize(None).normalize() if d.index.tz is not None \
                    else pd.to_datetime(d.index).normalize()
                d = d[~d.index.duplicated(keep="last")]
                return {f.lower(): d[f].reindex(columns=list(tickers)) for f in ("Close", "High", "Low", "Volume")
                        if f in d.columns.get_level_values(0)}
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"Yahoo download failed: {last}")


def _fetch_daily() -> None:
    tick = sorted(set(members()) | set(ALL_ETFS))
    _dump("daily.pkl", _download(tick, period="2y", interval="1d"))


def _fetch_live() -> None:
    from . import macro as MA
    tick = sorted(set(members()) | set(ALL_ETFS) | set(MA.MARKET_SYMBOLS))
    d = _download(tick, period="5d", interval="1d")
    d["fetched"] = time.time()
    _dump("live.pkl", d)


def _fetch_macro_market() -> None:
    from . import macro as MA
    d = _download(MA.MARKET_SYMBOLS, start="2000-01-01", interval="1d")
    _dump("market.pkl", {"close": d["close"]})


def _fetch_fred() -> None:
    """FRED one series at a time (it throttles bursts); give up early when the site is unreachable."""
    from ..gmacro.data import _fred_one
    from . import macro as MA
    old = _read("fred.pkl", {}) or {}
    got, fails = {}, 0
    for sid in MA.FRED_IDS:
        s = _fred_one(sid, tries=2)
        if s is not None and len(s):
            got[sid] = s
        else:
            fails += 1
            if fails >= 4 and not got:
                raise RuntimeError("FRED is not answering (kept the saved copy)")
        time.sleep(0.4)
    _dump("fred.pkl", {**old, **got})
    if len(got) < len(MA.FRED_IDS) * 0.7:
        raise RuntimeError(f"only {len(got)}/{len(MA.FRED_IDS)} FRED series fetched (kept the saved copy of the rest)")


def _fetch_vix_futures() -> None:
    from . import volstress as VS
    _dump("vx.pkl", VS.fetch_vx(vix_futures()))


def _fetch_cftc() -> None:
    import requests
    codes = ",".join(f"'{c}'" for c in CFTC_MARKETS)
    cols = ["report_date_as_yyyy_mm_dd", "cftc_contract_market_code", "open_interest_all"]
    for g in CFTC_GROUPS:
        sfx = "_all" if g == "dealer" else ""
        cols += [f"{g}_positions_long{sfx}", f"{g}_positions_short{sfx}"]
    r = requests.get(CFTC_URL, params={"$select": ",".join(cols), "$limit": 50000,
                                       "$where": f"cftc_contract_market_code in({codes}) and "
                                                 "report_date_as_yyyy_mm_dd >= '2010-01-01'"}, timeout=60)
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    if df.empty:
        raise RuntimeError("CFTC returned no rows")
    df = df.rename(columns={"report_date_as_yyyy_mm_dd": "date", "cftc_contract_market_code": "code",
                            "open_interest_all": "oi"})
    df.columns = [c.replace("_all", "") for c in df.columns]
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)
    for c in df.columns:
        if c not in ("date", "code"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
    _dump("cftc.pkl", df.sort_values(["code", "date"]).reset_index(drop=True))


# --------------------------------------------------------------------------------------------- readers
def constituents() -> pd.DataFrame | None:
    d = _read("constituents.json", None)
    if not d or not d.get("rows"):
        return None
    df = pd.DataFrame(d["rows"])
    df.attrs["as_of"] = d.get("as_of", "")
    return df


def members() -> list[str]:
    c = constituents()
    if c is not None:
        return list(c["ticker"])
    from ..universe import UNIVERSE
    return list(UNIVERSE)


def daily(with_live: bool = True) -> dict | None:
    """2 years of daily close/high/low/volume (members + ETFs), today's live bar on top when newer."""
    d = _read("daily.pkl", None)
    if not d:
        return None
    if with_live:
        lv = _read("live.pkl", None)
        if lv:
            d = {k: _over(d[k], lv.get(k)) for k in ("close", "high", "low", "volume") if k in d}
            d["fetched"] = lv.get("fetched")
    n = d["close"].notna().sum(axis=1)
    keep = n >= 0.5 * n.median()                 # weekend rows (crypto in the live snapshot) and holidays
    return {k: (v[keep] if isinstance(v, pd.DataFrame) else v) for k, v in d.items()}


def live() -> dict | None:
    return _read("live.pkl", None)


def _over(base: pd.DataFrame, top: pd.DataFrame | None) -> pd.DataFrame:
    if top is None or not len(top):
        return base
    top = top.reindex(columns=base.columns)
    top = top[top.index >= base.index[-1] - pd.Timedelta(days=7)]
    out = base.combine_first(top)
    out.update(top)
    return out.sort_index()


def cftc() -> pd.DataFrame | None:
    return _read("cftc.pkl", None)


def vix_futures() -> pd.DataFrame | None:
    return _read("vx.pkl", None)


def status() -> dict:
    s = _status()
    s["_worker"] = worker_alive()
    return s


# --------------------------------------------------------------------------------------------- breadth
def breadth(close: pd.DataFrame, volume: pd.DataFrame, high: pd.DataFrame | None = None,
            low: pd.DataFrame | None = None) -> pd.DataFrame:
    """Daily market-breadth series for a set of stocks."""
    c = close.where(close > 0)
    r = c.pct_change(fill_method=None)
    valid = r.notna()
    n = valid.sum(axis=1).replace(0, np.nan)
    adv, dec = (r > 0).sum(axis=1), (r < 0).sum(axis=1)
    out = pd.DataFrame(index=c.index)
    out["advancers"], out["decliners"], out["stocks"] = adv, dec, n
    out["pct_up"] = adv / n
    out["ad_line"] = (adv - dec).cumsum()
    for k in (20, 50, 200):
        ma = c.rolling(k, min_periods=int(k * 0.9)).mean()
        has = ma.notna() & c.notna()
        out[f"above_{k}d"] = (c > ma).where(has).sum(axis=1) / has.sum(axis=1).replace(0, np.nan)
    hi = (high if high is not None else c).rolling(252, min_periods=240).max()
    lo = (low if low is not None else c).rolling(252, min_periods=240).min()
    ok = hi.notna()
    out["new_highs"] = ((high if high is not None else c) >= hi).where(ok).sum(axis=1)
    out["new_lows"] = ((low if low is not None else c) <= lo).where(ok).sum(axis=1)
    out["hl_net"] = out["new_highs"] - out["new_lows"]
    v = volume.reindex_like(c)
    out["up_volume_share"] = v.where(r > 0).sum(axis=1) / v.where(valid).sum(axis=1).replace(0, np.nan)
    dv = (c * v).where(valid).sum(axis=1)
    out["dollar_volume"] = dv
    out["dollar_volume_vs_20d"] = dv / dv.rolling(20, min_periods=10).mean().shift(1)
    net = (adv - dec) / (adv + dec).replace(0, np.nan) * 1000                # ratio-adjusted net advances
    out["mcclellan"] = net.ewm(span=19, adjust=False).mean() - net.ewm(span=39, adjust=False).mean()
    out["mcclellan_sum"] = out["mcclellan"].cumsum()
    out["eq_weight_ret"] = r.mean(axis=1)
    out["median_ret"] = r.median(axis=1)
    return out


def snapshot(d: dict, cons: pd.DataFrame | None) -> pd.DataFrame:
    """Per stock on the last date: change, volume vs 20-day average (pace-adjusted while the session runs),
    dollar volume, position vs moving averages and contribution to the index's move."""
    c, v = d["close"], d["volume"]
    mem = [t for t in (cons["ticker"] if cons is not None else c.columns) if t in c.columns]
    c, v = c[mem], v[mem]
    last = c.index[-1]
    open_, frac = us_session()
    today = pd.Timestamp.now(tz="America/New_York").normalize().tz_localize(None)
    pace = frac if (open_ and last == today) else 1.0
    r1 = c.iloc[-1] / c.iloc[-2] - 1
    avg = v.iloc[-21:-1].mean()
    out = pd.DataFrame({"ticker": mem, "change": r1.values,
                        "rel_volume": (v.iloc[-1] / pace / avg).values,
                        "dollar_volume_m": (c.iloc[-1] * v.iloc[-1] / 1e6).values,
                        "chg_5d": (c.iloc[-1] / c.iloc[-6] - 1).values if len(c) > 6 else np.nan,
                        "chg_1m": (c.iloc[-1] / c.iloc[-22] - 1).values if len(c) > 22 else np.nan,
                        "vs_50d": (c.iloc[-1] / c.iloc[-50:].mean() - 1).values,
                        "vs_200d": (c.iloc[-1] / c.iloc[-200:].mean() - 1).values,
                        "off_52w_high": (c.iloc[-1] / c.iloc[-252:].max() - 1).values})
    if cons is not None:
        m = cons.set_index("ticker")
        out["name"] = out["ticker"].map(m["name"])
        out["sector"] = out["ticker"].map(m["sector"])
        out["weight"] = out["ticker"].map(m["weight"])
        out["contribution"] = out["weight"] * out["change"]
    out.attrs.update(date=last, pace=pace)
    return out


def sectors(snap: pd.DataFrame) -> pd.DataFrame:
    if "sector" not in snap:
        return pd.DataFrame()
    g = snap.groupby("sector")
    t = pd.DataFrame({"stocks": g.size(), "median_change": g["change"].median(),
                      "pct_up": g["change"].apply(lambda s: (s > 0).mean()),
                      "above_50d": g["vs_50d"].apply(lambda s: (s > 0).mean()),
                      "above_200d": g["vs_200d"].apply(lambda s: (s > 0).mean()),
                      "rel_volume": g["rel_volume"].median(), "weight": g["weight"].sum(),
                      "contribution": g["contribution"].sum(), "chg_1m": g["chg_1m"].median()})
    return t.sort_values("contribution", ascending=False).reset_index()


def concentration(snap: pd.DataFrame, top: int = 10) -> dict:
    """How much of today's index move came from its largest members."""
    if "contribution" not in snap or snap["contribution"].isna().all():
        return {}
    s = snap.dropna(subset=["contribution"])
    total = float(s["contribution"].sum())
    big = s.nlargest(top, "weight")
    return dict(index_move=total, top_move=float(big["contribution"].sum()),
                top_weight=float(big["weight"].sum()), eq_weight=float(s["change"].mean()),
                top=list(big["ticker"]))


# --------------------------------------------------------------------------------------------- flows
def cmf(close, high, low, volume, n: int = 20) -> pd.DataFrame:
    rng = (high - low).replace(0, np.nan)
    mfm = ((close - low) - (high - close)) / rng
    return (mfm * volume).rolling(n, min_periods=n // 2).sum() / volume.rolling(n, min_periods=n // 2).sum()


def flows(d: dict) -> pd.DataFrame:
    """Money-flow proxies per ETF (see module doc)."""
    et = [t for t in ALL_ETFS if t in d["close"].columns]
    c, v = d["close"][et], d["volume"][et]
    h, l = d.get("high", c)[et], d.get("low", c)[et]
    r = c.pct_change(fill_method=None)
    dv = c * v
    open_, frac = us_session()
    today = pd.Timestamp.now(tz="America/New_York").normalize().tz_localize(None)
    pace = frac if (open_ and c.index[-1] == today) else 1.0
    signed = (np.sign(r) * dv)
    avg20 = dv.iloc[-21:-1].mean()
    spy = c["SPY"] if "SPY" in c else None
    grp = {t: g for g, ts in FLOW_ETFS.items() for t in ts}
    rows = []
    for t in et:
        if c[t].dropna().shape[0] < 30:
            continue
        rows.append(dict(
            group=grp.get(t, ""), ticker=t, change=r[t].iloc[-1], chg_1w=c[t].iloc[-1] / c[t].iloc[-6] - 1,
            chg_1m=c[t].iloc[-1] / c[t].iloc[-22] - 1, dollar_volume_m=dv[t].iloc[-1] / 1e6,
            rel_volume=dv[t].iloc[-1] / pace / avg20[t] if avg20[t] else np.nan,
            net_flow_5d=signed[t].iloc[-5:].sum() / avg20[t] if avg20[t] else np.nan,
            net_flow_20d=signed[t].iloc[-20:].sum() / avg20[t] / 20 if avg20[t] else np.nan,
            cmf20=cmf(c[[t]], h[[t]], l[[t]], v[[t]]).iloc[-1, 0],
            rs_1m=(c[t].iloc[-1] / c[t].iloc[-22]) / (spy.iloc[-1] / spy.iloc[-22]) - 1 if spy is not None else np.nan))
    out = pd.DataFrame(rows)
    out.attrs["pace"] = pace
    return out


def rotation(close: pd.DataFrame, etfs=None, bench: str = "SPY", tail: int = 6) -> pd.DataFrame:
    """Relative-rotation points (weekly): RS ratio (relative strength vs its 13-week mean, 100 = average) and RS
    momentum (its 4-week rate of change, 100 = flat). Leading: both > 100; weakening: ratio > 100, momentum < 100;
    lagging: both < 100; improving: ratio < 100, momentum > 100."""
    etfs = [t for t in (etfs or list(SECTOR_ETFS)) if t in close.columns]
    w = close[etfs + [bench]].resample("W-FRI").last().dropna(how="all")
    rs = w[etfs].div(w[bench], axis=0)
    ratio = 100 * rs / rs.rolling(13, min_periods=8).mean()
    mom = 100 * ratio / ratio.shift(4)
    rows = []
    for t in etfs:
        x = pd.DataFrame({"ratio": ratio[t], "momentum": mom[t]}).dropna().iloc[-tail:]
        for i, (dte, r_) in enumerate(x.iterrows()):
            rows.append(dict(ticker=t, name=SECTOR_ETFS.get(t, t), date=dte, ratio=r_["ratio"],
                             momentum=r_["momentum"], step=i, last=i == len(x) - 1))
    return pd.DataFrame(rows)


def leverage_sentiment(d: dict) -> pd.DataFrame:
    """Daily share of dollar volume in the bull side of each leveraged pair (0.5 = balanced) and the average."""
    c, v = d["close"], d["volume"]
    out = {}
    for bull, bear in LEV_PAIRS:
        if bull in c and bear in c:
            b, s = c[bull] * v[bull], c[bear] * v[bear]
            out[f"{bull}/{bear}"] = b / (b + s).replace(0, np.nan)
    df = pd.DataFrame(out)
    if len(df.columns):
        df["average"] = df.mean(axis=1)
    return df


# --------------------------------------------------------------------------------------------- CFTC
def positioning(df: pd.DataFrame) -> pd.DataFrame:
    """Net positions (long - short) per trader group as a share of open interest, with history context."""
    rows = []
    for code, g in df.groupby("code"):
        g = g.sort_values("date").set_index("date")
        for grp, lab in CFTC_GROUPS.items():
            lo, sh = f"{grp}_positions_long", f"{grp}_positions_short"
            if lo not in g or sh not in g:
                continue
            net = (g[lo] - g[sh]) / g["oi"].replace(0, np.nan)
            net = net.dropna()
            if len(net) < 10:
                continue
            h3 = net[net.index > net.index[-1] - pd.DateOffset(years=3)]
            rows.append(dict(market=CFTC_MARKETS.get(code, code), code=code, group=lab, date=net.index[-1],
                             net_pct_oi=net.iloc[-1], chg_1w=net.iloc[-1] - net.iloc[-2] if len(net) > 1 else np.nan,
                             chg_4w=net.iloc[-1] - net.iloc[-5] if len(net) > 4 else np.nan,
                             z3y=(net.iloc[-1] - h3.mean()) / h3.std() if h3.std() else np.nan,
                             pct_since_2010=float((net <= net.iloc[-1]).mean()),
                             net_contracts=float(g[lo].iloc[-1] - g[sh].iloc[-1])))
    out = pd.DataFrame(rows)
    if len(out):
        order = {c: i for i, c in enumerate(CFTC_MARKETS)}
        out = out.assign(_o=out["code"].map(order)).sort_values(["_o"], kind="stable").drop(columns="_o")
    return out.reset_index(drop=True)


def positioning_history(df: pd.DataFrame, code: str) -> pd.DataFrame:
    g = df[df["code"] == code].sort_values("date").set_index("date")
    out = {}
    for grp, lab in CFTC_GROUPS.items():
        lo, sh = f"{grp}_positions_long", f"{grp}_positions_short"
        if lo in g and sh in g:
            out[lab] = (g[lo] - g[sh]) / g["oi"].replace(0, np.nan)
    return pd.DataFrame(out)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="python -m qts.gui.marketwatch")
    ap.add_argument("--refresh", nargs="*", help=f"parts: {', '.join(TTL)} (none = everything stale)")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args(argv)
    if a.refresh is not None:
        LOCK.parent.mkdir(parents=True, exist_ok=True)
        parts = a.refresh or due()
        LOCK.write_text(json.dumps(dict(pid=os.getpid(), parts=parts, started=time.time())))
        try:
            refresh(parts)
        finally:
            try:
                if json.loads(LOCK.read_text()).get("pid") == os.getpid():
                    LOCK.unlink()
            except Exception:
                pass
    else:
        print(json.dumps(status(), indent=1, default=str))


if __name__ == "__main__":
    main()
