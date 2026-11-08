"""Feature matrix + labels.

Output: long DataFrame indexed by (date, ticker). Stock-specific features are
cross-sectionally rank-normalised to [-1, 1] per date (a robust analogue of
RevIN for a cross-sectional model); a handful of market-context features are
broadcast to every ticker so the trees can learn regime interactions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import CFG
from ..data.store import MarketData
from ..universe import TICKER_THEME
from . import indicators as ind

MIN_HISTORY = 260  # bars a ticker needs before it is eligible


def _week_ids(idx: pd.DatetimeIndex) -> pd.Index:
    return idx.to_period("W-FRI")


def _prev_week(weekly: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.DataFrame:
    """For each day, the value as of the end of the PREVIOUS completed week."""
    wk = _week_ids(idx)
    prev = weekly.shift(1)
    return prev.reindex(wk).set_axis(idx)


def weekly_partial(c: pd.DataFrame):
    """Weekly EMA10/EMA30/RSI14 evaluated on the in-progress week (live == backtest).

    value_t = recursive update of the last completed-week state with today's close.
    """
    wk = _week_ids(c.index)
    wc = c.groupby(wk).last()                          # completed weekly closes (by week id)
    a10, a30 = 2 / 11, 2 / 31
    e10 = wc.ewm(span=10, adjust=False, min_periods=10).mean()
    e30 = wc.ewm(span=30, adjust=False, min_periods=30).mean()
    d = wc.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    dn = (-d).clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    pe10, pe30, pup, pdn, pwc = (_prev_week(x, c.index) for x in (e10, e30, up, dn, wc))
    E10 = a10 * c + (1 - a10) * pe10
    E30 = a30 * c + (1 - a30) * pe30
    dd = c - pwc
    U = dd.clip(lower=0) / 14 + pup * 13 / 14
    D = (-dd).clip(lower=0) / 14 + pdn * 13 / 14
    rsi = 100 - 100 / (1 + U / D.replace(0, np.nan))
    return E10, E30, rsi


def group_stats(x: pd.DataFrame):
    groups = pd.Series({t: TICKER_THEME.get(t, "other") for t in x.columns})
    mean = x.T.groupby(groups).transform("mean").T
    std = x.T.groupby(groups).transform("std").T
    return mean, std


def stock_features(md: MarketData) -> dict[str, pd.DataFrame]:
    p = md.stocks
    o, h, l, c, v = p.open, p.high, p.low, p.close, p.volume
    lr = np.log(c).diff()
    a14 = ind.atr(h, l, c, 14)
    f: dict[str, pd.DataFrame] = {}
    emas = {k: ind.ema(c, k) for k in (9, 21, 50, 200)}
    for k, e in emas.items():
        f[f"ema{k}_dist"] = (c - e) / a14
    mh = ind.macd_hist(c) / a14
    f["macd_hist"], f["macd_slope"], f["macd_accel"] = mh, mh.diff(), mh.diff().diff()
    adx, dis = ind.adx(h, l, c)
    f["adx"], f["di_spread"] = adx, dis
    f["rsi14"] = ind.rsi(c)
    lo, mid, up = ind.bollinger(c)
    f["bb_pctb"] = (c - lo) / (up - lo)
    f["bb_width"] = (up - lo) / mid
    klo, kup = ind.keltner(h, l, c)
    squeeze = ((lo > klo) & (up < kup)).astype(float)
    f["squeeze"] = squeeze.rolling(5).mean()
    f["squeeze_release"] = ((squeeze.shift(1) == 1) & (squeeze == 0)).astype(float).rolling(5).max()
    f["rvol"] = v / v.rolling(20).mean()
    f["rvol5"] = v.rolling(5).mean() / v.rolling(60).mean()
    ob = ind.obv(c, v)
    f["obv_slope"] = (ob - ob.shift(20)) / v.rolling(20).sum()
    f["mfi"] = ind.mfi(h, l, c, v)
    f["cmf"] = ind.cmf(h, l, c, v)
    f["hi52_prox"] = c / c.rolling(252).max() - 1
    for n in (5, 21, 63, 126):
        f[f"ret{n}"] = c / c.shift(n) - 1
    f["mom12_1"] = c.shift(21) / c.shift(252) - 1
    vol20 = lr.rolling(20).std()
    f["vol20"], f["vol60"] = vol20, lr.rolling(60).std()
    f["vol_ratio"] = vol20 / f["vol60"]
    f["var_ratio"] = ind.variance_ratio(lr)
    spy = md.context.close["SPY"]
    qqq = md.context.close["QQQ"]
    f["beta"] = ind.rolling_beta(lr, np.log(spy).diff())
    f["rs_qqq63"] = f["ret63"].sub(qqq / qqq.shift(63) - 1, axis=0)
    gm, gs = group_stats(f["ret63"])
    f["rs_group63"] = f["ret63"] - gm
    f["group_mom63"] = gm
    gm21, gs21 = group_stats(f["ret21"])
    f["group_z21"] = (f["ret21"] - gm21) / gs21.replace(0, np.nan)
    f["dollar_vol"] = np.log((p.raw_close * v).rolling(20).mean())
    # weekly resolution
    w10, w30, wrsi = weekly_partial(c)
    f["w_ema10_dist"] = c / w10 - 1
    f["w_ema30_dist"] = c / w30 - 1
    f["w_rsi"] = wrsi
    # multi-timeframe alignment score A in [-1, 1]
    parts = [np.sign(c - emas[21]), np.sign(emas[21] - emas[50]), np.sign(emas[50] - emas[200]),
             np.sign(c - w10), np.sign(w10 - w30)]
    f["align_A"] = sum(parts) / len(parts)
    eligible = c.notna().cumsum() >= MIN_HISTORY
    for k in f:
        f[k] = f[k].where(eligible)
    f["_eligible"] = eligible & c.notna() & o.notna()
    f["_vol20"] = vol20
    return f


def context_features(md: MarketData) -> pd.DataFrame:
    cx = md.context.close
    spy = cx["SPY"]
    out = pd.DataFrame(index=cx.index)
    out["mkt_vix"] = cx["^VIX"]
    out["mkt_term"] = cx["^VIX"] / cx["^VIX3M"]
    out["mkt_spy63"] = spy / spy.shift(63) - 1
    out["mkt_spy_200"] = spy / spy.rolling(200).mean() - 1
    out["mkt_credit63"] = (cx["HYG"] / cx["IEF"]).pct_change(63)
    if "T10Y2Y" in md.macro:
        out["mkt_curve"] = md.macro["T10Y2Y"].ffill()
    return out


KEEP_RAW = {"align_A"}  # bounded already; keep raw


def build_features(md: MarketData) -> tuple[pd.DataFrame, dict]:
    f = stock_features(md)
    elig = f.pop("_eligible")
    vol20 = f.pop("_vol20")
    cols = {}
    for k, x in f.items():
        x = x.where(elig)
        if k in KEEP_RAW:
            cols[k] = x
        else:
            r = x.rank(axis=1, pct=True)
            cols[k] = 2 * r - 1
    long = pd.concat({k: v.stack(future_stack=True) for k, v in cols.items()}, axis=1)
    long.index.names = ["date", "ticker"]
    mask = elig.stack(future_stack=True).reindex(long.index).fillna(False).astype(bool)
    long = long[mask]
    ctx = context_features(md)
    long = long.join(ctx, on="date")
    raw = {"align_A": f["align_A"], "vol20": vol20, "eligible": elig}
    return long.astype("float32"), raw


def build_labels(md: MarketData, vol20: pd.DataFrame, horizon: int | None = None) -> pd.DataFrame:
    """Forward excess return from open(t+1) to open(t+1+h); decided at close t.

    Returns long frame with: fwd (raw), fwd_ex (minus cross-sectional mean),
    z (vol-scaled excess) and decile (0..9, cross-sectional per date).
    """
    h = horizon or CFG.horizon
    o = md.stocks.open
    fwd = o.shift(-(h + 1)) / o.shift(-1) - 1
    ex = fwd.sub(fwd.mean(axis=1), axis=0)
    z = ex / (vol20 * np.sqrt(h))
    r = z.rank(axis=1, pct=True)
    dec = np.floor(r * CFG.n_deciles).clip(upper=CFG.n_deciles - 1)
    out = pd.concat({"fwd": fwd.stack(), "fwd_ex": ex.stack(), "z": z.stack(), "decile": dec.stack()}, axis=1)
    out.index.names = ["date", "ticker"]
    return out.dropna()
