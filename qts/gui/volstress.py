"""Volatility & credit stress view for the dashboard's Macro tab (no Streamlit here, so it can be tested).

* VIX futures: Cboe's free daily files, one per monthly contract (settlement prices since 2013), cached by
  qts.gui.marketwatch (part "vix_futures"). curve() = the term structure on a day; vx_series() = front / second month,
  contango (second month over front month) and the future's premium over the VIX.
* gauges(): volatility and credit gauges now, each with its percentile turned so that 100% = most stressed.
* events(): past VIX spikes / crashes (a move of at least `size` from the low / high of the previous `days` days).
* event_study(): where each gauge stood around those events. Day 0 is the VIX's low (high) before the move, which is
  only known afterwards, so this describes what happened; it is not evidence of a warning.
* lead_test(): the actual test. On every day, using only what was known that day: did the gauge separate the days
  followed by a VIX spike / crash within h days from the others? AUC 0.5 = no information, 1 = perfect. A low VIX
  makes a large % jump easier and a high one a large % fall, so the main number compares only days with a similar VIX
  level (BANDS bands). The interval resamples blocks of 63 days, because neighbouring days share the same event.
  REVISED gauges are left out: their published history is re-estimated later, so past values contain the future (the
  NFCI's weekly change correlates +0.17 with the VIX's change the week AFTER, and its AUC for spikes, 0.71, falls to
  0.53 when it is used three weeks later; 2026-12-27).
"""
from __future__ import annotations

import io
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from . import macro as MA

VX_URL = "https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{d}.csv"
VX_FIRST = (2013, 1)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# gauge -> (label, group, +1 when a high value means stress / -1 when a low one does, clear stress gauge?)
GAUGES: dict[str, tuple[str, str, int, bool]] = {
    "^VIX": ("VIX", "Volatility", 1, True),
    "vix_term": ("VIX / 3-month VIX", "Volatility", 1, True),
    "vx_contango": ("VIX futures: 2nd month vs front", "Volatility", -1, True),
    "vx_basis": ("VIX futures: front month vs VIX", "Volatility", -1, True),
    "vrp": ("VIX minus S&P's last-month volatility", "Volatility", -1, False),
    "^VVIX": ("Vol of VIX (VVIX)", "Volatility", 1, True),
    "^SKEW": ("CBOE SKEW", "Volatility", 1, False),
    "^VXN": ("Nasdaq-100 VIX", "Volatility", 1, True),
    "^MOVE": ("Treasury vol (MOVE)", "Volatility", 1, True),
    "^OVX": ("Oil VIX", "Volatility", 1, True),
    "BAMLH0A0HYM2": ("High-yield spread (OAS)", "Credit", 1, True),
    "BAMLC0A0CM": ("Investment-grade spread (OAS)", "Credit", 1, True),
    "BAA10Y": ("Baa - 10y spread", "Credit", 1, True),
    "hyg_ief": ("High-yield vs Treasuries (HYG/IEF)", "Credit", -1, True),
    "NFCI": ("Chicago Fed financial conditions", "Credit", 1, True),
    "STLFSI4": ("St. Louis Fed financial stress", "Credit", 1, True),
    "vx_lev_net": ("Hedge funds' net VIX futures (% of open interest)", "Futures", -1, False),
    "^SPX": ("S&P 500", "Futures", -1, False),
    "CL=F": ("WTI crude", "Futures", -1, False),
    "GC=F": ("Gold", "Futures", 1, False),
    "cu_au": ("Copper / gold", "Futures", -1, False),
    "DX-Y.NYB": ("US dollar index", "Futures", 1, False),
    "USDKRW=X": ("USD/KRW", "Futures", 1, False),
}
REVISED = ("NFCI", "STLFSI4")
BANDS = 20
LUCK_MAX = 5        # most checks (of ~57) that "held up" in any of 100 runs with the gauges shifted in time against
                    # the VIX, so with nothing to find; on average 1-3% of checks pass that way (2026-12-27)
MIN_EPISODES = 8    # separate spikes / crashes needed for a verdict
CFTC_LAG = 4
VIEWS = ("level", "1-week change", "1-month change")
OWN = {"vx_contango": ("pct_pts", "%"), "vx_basis": ("pct_pts", "%"), "vrp": ("abs", ""), "vx_lev_net": ("pct_pts", "%")}


# --------------------------------------------------------------------------------------------- VIX futures data
def vx_expiry(year: int, month: int) -> pd.Timestamp:
    """Regular expiry of a monthly VIX future: the Wednesday 30 days before the next month's third Friday."""
    n = pd.Timestamp(year, month, 1) + pd.DateOffset(months=1)
    third_friday = n + pd.Timedelta(days=(4 - n.weekday()) % 7 + 14)
    return third_friday - pd.Timedelta(days=30)


def _get(url: str) -> str | None:
    """The file's text, None when Cboe has no such file; raises when the site cannot be reached."""
    import requests
    last = None
    for i in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=20)
            if r.status_code in (403, 404):
                return None
            r.raise_for_status()
            return r.text
        except requests.RequestException as e:
            last = e
            time.sleep(1 + i)
    raise RuntimeError(f"Cboe did not answer: {last}")


def parse_vx(text: str, expiry: pd.Timestamp) -> pd.DataFrame:
    d = pd.read_csv(io.StringIO(text))
    out = pd.DataFrame({"date": pd.to_datetime(d["Trade Date"], errors="coerce"), "expiry": expiry,
                        "settle": pd.to_numeric(d["Settle"], errors="coerce"),
                        "volume": pd.to_numeric(d["Total Volume"], errors="coerce"),
                        "oi": pd.to_numeric(d["Open Interest"], errors="coerce")})
    return out[out["date"].notna() & (out["settle"] > 0)]


def fetch_vx(old: pd.DataFrame | None = None, today: pd.Timestamp | None = None, get=None) -> pd.DataFrame:
    """All monthly contracts since VX_FIRST: expired ones already in `old` are kept, the rest downloaded."""
    get = get or _get
    today = (today or pd.Timestamp.now()).normalize()
    months = pd.period_range(pd.Period(year=VX_FIRST[0], month=VX_FIRST[1], freq="M"), today.to_period("M") + 9, freq="M")
    done = {}
    if old is not None and len(old):
        for e, g in old.groupby("expiry"):
            if e < today - pd.Timedelta(days=7) and g["date"].max() >= e - pd.Timedelta(days=5):
                done[e.to_period("M")] = g

    def one(m):
        e = vx_expiry(m.year, m.month)
        for k in (0, -1, 1):                          # a holiday moves the expiry by a day
            x = e + pd.Timedelta(days=k)
            txt = get(VX_URL.format(d=f"{x:%Y-%m-%d}"))
            if txt:
                return parse_vx(txt, x)
        return None
    todo = [m for m in months if m not in done]
    with ThreadPoolExecutor(4) as ex:
        got = [g for g in ex.map(one, todo) if g is not None and len(g)]
    if not got:
        raise RuntimeError("Cboe returned no VIX futures files")
    return pd.concat([*done.values(), *got]).sort_values(["date", "expiry"]).reset_index(drop=True)


def curve(vx: pd.DataFrame, asof=None) -> pd.DataFrame:
    """The futures curve on the last trading day up to `asof`: expiry, days to expiry, settle, volume, oi."""
    d = vx if asof is None else vx[vx["date"] <= pd.Timestamp(asof)]
    if d.empty:
        return pd.DataFrame()
    d = d[(d["date"] == d["date"].max()) & (d["expiry"] > d["date"])].sort_values("expiry")
    return d.assign(days=(d["expiry"] - d["date"]).dt.days).reset_index(drop=True)


def vx_series(vx: pd.DataFrame, vix: pd.Series | None = None) -> pd.DataFrame:
    """Per day: m1, m2 (front and second month), contango = m2/m1 - 1 (negative = backwardation) and, given the VIX, basis = m1/VIX - 1. A contract stops counting on its expiry day."""
    d = vx[vx["expiry"] > vx["date"]].sort_values(["date", "expiry"]).copy()
    d["k"] = d.groupby("date").cumcount() + 1
    d["days"] = (d["expiry"] - d["date"]).dt.days
    d = d[d["k"] <= 2]
    p = d.pivot(index="date", columns="k", values="settle").reindex(columns=[1, 2])
    t = d.pivot(index="date", columns="k", values="days").reindex(columns=[1, 2])
    # skip days whose front contract is missing from the files (the first contract would be over ~5 weeks away)
    ok = p[1].notna() & p[2].notna() & (t[1] <= 36)
    p = p[ok]
    out = pd.DataFrame({"m1": p[1], "m2": p[2], "contango": p[2] / p[1] - 1})
    if vix is not None and len(vix):
        out["basis"] = out["m1"] / vix.reindex(out.index) - 1
    out.index.name = "date"
    return out


# --------------------------------------------------------------------------------------------- the gauges
def panel(fred: dict, close: pd.DataFrame, vx: pd.DataFrame | None = None, cftc: pd.DataFrame | None = None) -> pd.DataFrame:
    """Every gauge on the VIX's trading days, as known at that day's close (FRED and CFTC values only from their
    publication). Columns = GAUGES keys that have data."""
    vix = close["^VIX"].dropna() if "^VIX" in close else pd.Series(dtype=float)
    if not len(vix):
        return pd.DataFrame()
    days = vix.index
    out = {}
    for k in GAUGES:
        if k in MA.INDICATORS:
            out[k] = MA.pit_daily(k, fred, close, days)
    if "^SPX" in close:
        spx = close["^SPX"].reindex(days)
        rv = np.log(spx).diff().rolling(21, min_periods=15).std() * np.sqrt(252) * 100
        out["vrp"] = vix - rv
    if vx is not None and len(vx):
        s = vx_series(vx, vix)
        out["vx_contango"] = s["contango"].reindex(days).ffill(limit=5) * 100
        out["vx_basis"] = s["basis"].reindex(days).ffill(limit=5) * 100
    if cftc is not None and len(cftc):
        c = cftc[cftc["code"] == "1170E1"].set_index("date").sort_index()
        n = ((c["lev_money_positions_long"] - c["lev_money_positions_short"]) / c["oi"] * 100).dropna()
        n.index = n.index + pd.Timedelta(days=CFTC_LAG)       # Tuesday's positions, published Friday afternoon
        n = n[~n.index.duplicated(keep="last")]
        out["vx_lev_net"] = n.reindex(n.index.union(days)).ffill(limit=30).reindex(days)
    P = pd.DataFrame(out, index=days)
    return P[[k for k in GAUGES if k in P and P[k].notna().sum() > 60]]


def _asof(key: str, fred: dict, close: pd.DataFrame, P: pd.DataFrame, vx=None, cftc=None):
    """Date of the gauge's latest underlying observation (P carries slow series forward)."""
    last = P.index[-1]
    if key in MA.INDICATORS:
        s = MA.series(key, fred, close)
        lag = MA.fred_lag(MA.INDICATORS[key][3]) if MA.INDICATORS[key][2] == "fred" else 0
        s = s[s.index + pd.Timedelta(days=lag) <= last]
        return s.index[-1] if len(s) else pd.NaT
    if key.startswith("vx_") and key != "vx_lev_net" and vx is not None and len(vx):
        return vx["date"].max()
    if key == "vx_lev_net" and cftc is not None and len(cftc):
        d = cftc.loc[cftc["code"] == "1170E1", "date"]
        return d[d + pd.Timedelta(days=CFTC_LAG) <= last].max()
    return P[key].last_valid_index()


def zone(p: float) -> str:
    return "" if p != p else "stress" if p >= 0.95 else "elevated" if p >= 0.8 else "normal" if p >= 0.3 else "calm"


def gauges(P: pd.DataFrame, fred: dict, close: pd.DataFrame, vx=None, cftc=None, years: int = 10) -> pd.DataFrame:
    """One row per gauge: latest value, changes, and its stress percentile (100% = most stressed in `years`)."""
    rows = []
    for k in P:
        lab, grp, sign, clear = GAUGES[k]
        s = P[k].dropna()
        h = s[s.index > s.index[-1] - pd.DateOffset(years=years)]
        p = float((h * sign <= s.iloc[-1] * sign).mean()) if len(h) >= 250 else np.nan
        kind, unit = (MA.INDICATORS[k][4], MA.INDICATORS[k][6]) if k in MA.INDICATORS else OWN[k]
        ch = {c: ((s.iloc[-1] / s.iloc[-1 - n] - 1) if kind == "pct" else s.iloc[-1] - s.iloc[-1 - n])
              if len(s) > n else np.nan for c, n in (("d1", 1), ("w1", 5), ("m1", 21))}
        rows.append(dict(key=k, gauge=lab, group=grp, value=float(s.iloc[-1]), **ch, kind=kind, unit=unit,
                         stress_pct=p if clear else np.nan, zone=zone(p) if clear else "",
                         as_of=_asof(k, fred, close, P, vx, cftc)))
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- spikes and crashes
def events(vix: pd.Series, kind: str = "spike", size: float = 0.4, days: int = 5, gap: int = 21) -> pd.DataFrame:
    """VIX spikes (up at least `size` from the lowest close of the previous `days` days) or crashes (down at least
    `size` from the highest). One row per episode: a new one starts only after `gap` days and once the condition has
    lapsed. start = that low / high, trigger = the day the size was reached, extreme = the furthest close within `gap`
    days of the trigger."""
    v = vix.dropna()
    a = v.values
    up = kind == "spike"
    rows, last, armed = [], -10 ** 6, True
    for i in range(days, len(a)):
        w = a[i - days:i + 1]
        j = int(np.argmin(w) if up else np.argmax(w))
        hit = a[i] / w[j] - 1 >= size if up else a[i] / w[j] - 1 <= -size
        if not hit:
            armed = True
        elif armed and i - last > gap:
            f = a[i:i + gap + 1]
            m = i + int(np.argmax(f) if up else np.argmin(f))
            s = i - days + j
            rows.append(dict(start=v.index[s], trigger=v.index[i], extreme=v.index[m], vix_start=a[s], vix_trigger=a[i],
                             vix_extreme=a[m], move=a[m] / a[s] - 1, days_to_extreme=m - s))
            last, armed = i, False
    return pd.DataFrame(rows, columns=["start", "trigger", "extreme", "vix_start", "vix_trigger", "vix_extreme",
                                       "move", "days_to_extreme"])


def add_index(ev: pd.DataFrame, spx: pd.Series, h: int = 21) -> pd.DataFrame:
    """The S&P 500 over each event (start to extreme) and over the h trading days after the trigger."""
    s = spx.dropna()
    fwd = (s.shift(-h) / s - 1)
    return ev.assign(spx_during=[s.asof(b) / s.asof(a) - 1 for a, b in zip(ev["start"], ev["extreme"])],
                     spx_after=[fwd.get(t, np.nan) for t in ev["trigger"]])


def zscores(P: pd.DataFrame, n: int = 252) -> pd.DataFrame:
    """Distance from the past year's average in standard deviations, turned so that up = more stress."""
    z = (P - P.rolling(n, min_periods=n // 2).mean()) / P.rolling(n, min_periods=n // 2).std()
    return z.replace([np.inf, -np.inf], np.nan) * pd.Series({k: GAUGES[k][2] for k in P})


def event_study(ev: pd.DataFrame, P: pd.DataFrame, pre: int = 20, post: int = 20) -> tuple[pd.DataFrame, pd.Series]:
    """(median stress z-score per gauge from `pre` days before to `post` days after the start, events per gauge)."""
    Z = zscores(P)
    pos = [int(p) for p in P.index.get_indexer(ev["start"]) if p >= 0]
    rng = np.arange(-pre, post + 1)
    out, n = {}, {}
    for k in Z:
        a = Z[k].values
        M = np.array([[a[p + r] if 0 <= p + r < len(a) else np.nan for r in rng] for p in pos])
        M = M[np.isfinite(M[:, :pre + 1]).all(axis=1)] if len(M) else M
        if len(M) >= 3:
            out[k], n[k] = np.nanmedian(M, axis=0), len(M)
    return pd.DataFrame(out, index=pd.Index(rng, name="day")), pd.Series(n, dtype=int)


# --------------------------------------------------------------------------------------------- did anything lead?
def target(vix: pd.Series, kind: str, size: float, h: int) -> pd.Series:
    """1.0 on days when the VIX closes at least `size` higher (spike) / lower (crash) within the next h days, else
    0.0; NaN when the h days are not over yet and it has not happened so far."""
    v = vix.dropna()
    F = pd.concat([v.shift(-i) for i in range(1, h + 1)], axis=1)
    y = (F.max(axis=1) >= v * (1 + size)) if kind == "spike" else (F.min(axis=1) <= v * (1 - size))
    return y.astype(float).where(y | F.notna().all(axis=1))


def features(P: pd.DataFrame, view: str) -> pd.DataFrame:
    """level: vs its own past year (z-score); changes: percent for prices, difference for the rest."""
    if view == "level":
        z = (P - P.rolling(252, min_periods=126).mean()) / P.rolling(252, min_periods=126).std()
        return z.replace([np.inf, -np.inf], np.nan)
    n = 5 if view == "1-week change" else 21
    pct = [k for k in P if k in MA.INDICATORS and MA.INDICATORS[k][4] == "pct"]
    out = P - P.shift(n)
    out[pct] = P[pct] / P[pct].shift(n) - 1
    return out.replace([np.inf, -np.inf], np.nan)


def _auc(H1: np.ndarray, H0: np.ndarray) -> np.ndarray:
    """AUC from histograms of positives / negatives (..., strata, bins), pairs compared within a stratum only."""
    below = np.cumsum(H0, axis=-1) - H0
    u = (H1 * (below + 0.5 * H0)).sum(axis=(-1, -2))
    n = (H1.sum(axis=-1) * H0.sum(axis=-1)).sum(axis=-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, u / n, np.nan)


def auc_test(x: pd.Series, y: pd.Series, strata: pd.Series | None = None, block: int = 63, reps: int = 1000,
             bins: int = 60, level: float = 0.99, seed: int = 0) -> dict | None:
    """AUC of x for y with a block-bootstrap interval. strata: compare only days of the same stratum."""
    d = pd.DataFrame({"x": x, "y": y, "s": 0 if strata is None else strata}).dropna()
    if len(d) < 500 or d["y"].sum() < 10 or d["x"].nunique() < 5:
        return None
    at = np.flatnonzero(d["y"].values == 1)
    episodes = 1 + int((np.diff(at) > 21).sum())
    if episodes < MIN_EPISODES:
        return None
    b = pd.qcut(d["x"].rank(method="average"), bins, labels=False, duplicates="drop").values.astype(int)
    s = pd.factorize(d["s"], sort=True)[0]
    blk = np.arange(len(d)) // block
    shape = (blk[-1] + 1, s.max() + 1, b.max() + 1)
    H1, H0 = np.zeros(shape), np.zeros(shape)
    pos = d["y"].values == 1
    np.add.at(H1, (blk[pos], s[pos], b[pos]), 1)
    np.add.at(H0, (blk[~pos], s[~pos], b[~pos]), 1)
    a = float(_auc(H1.sum(0), H0.sum(0)))
    W = np.random.default_rng(seed).multinomial(shape[0], np.full(shape[0], 1 / shape[0]), size=reps).astype(float)
    boot = _auc(np.tensordot(W, H1, axes=(1, 0)), np.tensordot(W, H0, axes=(1, 0)))
    lo, hi = np.nanquantile(boot, [(1 - level) / 2, (1 + level) / 2])
    half = shape[0] // 2
    return dict(auc=a, lo=float(lo), hi=float(hi), first_half=float(_auc(H1[:half].sum(0), H0[:half].sum(0))),
                second_half=float(_auc(H1[half:].sum(0), H0[half:].sum(0))), n=len(d), base=float(d["y"].mean()),
                episodes=episodes, since=d.index[0])


def lead_test(P: pd.DataFrame, vix: pd.Series, kind: str = "spike", size: float = 0.4, h: int = 10,
              years: float | None = None, reps: int = 1000) -> pd.DataFrame:
    """Every gauge in every view against "a VIX spike / crash of `size` within h days", strongest first.

    auc: at a similar VIX level (BANDS bands); auc_raw: without that control. warns_when: 'high' or 'low'. rate_top:
    how often it happened in the gauge's most-warning fifth, against the base rate of the same days. held_up: the 99%
    interval excludes 0.5 and both halves of the history point the same way."""
    y = target(vix, kind, size, h)
    if years:
        y = y[y.index > y.index[-1] - pd.DateOffset(years=int(years))]
    lv = vix.reindex(y.index)
    band = pd.qcut(lv.rank(method="first"), BANDS, labels=False)
    rows = []
    for view in VIEWS:
        X = features(P[[k for k in P if k not in REVISED]], view).reindex(y.index)
        for k in X:
            r = auc_test(X[k], y, band, reps=reps)
            if r is None or r["auc"] != r["auc"]:
                continue
            raw = auc_test(X[k], y, None, reps=1)
            high = r["auc"] >= 0.5
            d = pd.DataFrame({"x": X[k], "y": y}).dropna()
            q = pd.qcut(d["x"].rank(method="first"), 5, labels=False)
            xs = X[k].dropna()
            now = float((d["x"] <= xs.iloc[-1]).mean()) if len(xs) else np.nan
            same = (r["first_half"] - 0.5) * (r["second_half"] - 0.5) > 0
            rows.append(dict(key=k, gauge=GAUGES[k][0], group=GAUGES[k][1], view=view, auc=r["auc"], lo=r["lo"], hi=r["hi"],
                             auc_raw=raw["auc"], first_half=r["first_half"], second_half=r["second_half"],
                             warns_when="high" if high else "low", strength=abs(r["auc"] - 0.5),
                             rate_top=float(d["y"][q == (4 if high else 0)].mean()), base=r["base"],
                             now_pct=now if high else 1 - now, held_up=bool((r["lo"] > 0.5 or r["hi"] < 0.5) and same),
                             since=r["since"], n=r["n"], episodes=r["episodes"]))
    return pd.DataFrame(rows).sort_values("strength", ascending=False).reset_index(drop=True) if rows else pd.DataFrame()
