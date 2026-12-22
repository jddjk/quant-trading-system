"""Leveraged / inverse ETF screener: ranks 2x / 3x / inverse products and gives bear / base / bull target prices
with how long the current trend is likely to last.

    python -m qts.letf_screen            -> <data folder>/letf_screen/latest.csv (+ dashboard tab)
    python -m qts.letf_screen --validate -> walk-forward check of the ranking and of the target ranges

Method (empirical, few assumptions; reports/LETF_SCREENER.md):
1. Trend state of each underlying index: "up" while it closes above its 200-day average, "down" while below.
   An episode lasts until the close crosses the average the other way.
2. From the history of ~21 underlyings since 1998 (pooled, returns scaled by each index's own volatility), look at
   every past day in the same situation: same trend direction, similar trend age, same macro regime (growth /
   inflation quadrant from jobless claims, credit spreads, yield curve, financial conditions, CPI, breakevens;
   publication delays respected). Measure what happened next: days until the trend ended, and the index's move
   until then (and over the next 21 trading days).
3. Bear / base / bull = the 25th / 50th / 75th percentile of those outcomes, converted to each product's price with
   the exact daily-reset formula (log return of a daily-rebalanced L x fund):
       L x r_index - L(L-1)/2 x sigma^2 x t - (L-1) x T-bill x t - fees x t
   so 3x and inverse products carry their real volatility decay. Exit level = the product's price if the index
   fell back to its 200-day average (trend ends).
4. Score = expected 21-trading-day product return (from the same matched history) per unit of the product's own
   one-month volatility. Shortlist (validated walk-forward 2008-2026): trend-aligned LONG products with a positive
   expected month, least volatile index first (+18%/yr, Sharpe 0.68); picking the highest scores instead did
   poorly, and inverse products in confirmed downtrends lost money in 86% of months (decay in bear-market rallies).
Everything uses only data available at the time; --validate re-runs it month by month since 2008.
"""
from __future__ import annotations

import os
import time

import numpy as np
import pandas as pd

from ..config import CACHE_DIR, ROOT
from .catalog import PRODUCTS, UNDERLYINGS

AGE_BINS = [0, 20, 60, 120, 250, 100000]
AGE_LABELS = ["0-1 month", "1-3 months", "3-6 months", "6-12 months", "1 year+"]
FEE = 0.0095                 # typical leveraged ETF expense ratio
H1M = 21


def _cache(name):
    d = CACHE_DIR / "letf_screen"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{name}.pkl"


def load(max_age_h: float = 6.0) -> dict:
    p = _cache("prices")
    fresh = p.exists() and (time.time() - p.stat().st_mtime) < max_age_h * 3600
    if fresh or (os.environ.get("QTS_OFFLINE") and p.exists()):
        px = pd.read_pickle(p)
    else:
        import yfinance as yf
        px = yf.download(sorted(set(UNDERLYINGS) | set(PRODUCTS) | {"^IRX"}), start="1998-01-01", auto_adjust=True,
                         progress=False)["Close"].sort_index()
        px.to_pickle(p)
    px = px[px.index.dayofweek < 5]
    rf = (px["^IRX"].ffill() / 100).fillna(0.03)
    try:
        from ..macro_letf.data import macro
        from ..macro_letf.research import fred_features, macro_regime
        mf = fred_features(macro()).reindex(px.index, method="ffill")
        regime = macro_regime(mf).where(mf["cpi_accel"].notna(), "unknown")
    except Exception as e:
        print(f"[letf_screen] macro data unavailable ({e}); regime ignored")
        regime = pd.Series("unknown", index=px.index)
    return dict(px=px, rf=rf, regime=regime)


def states(px: pd.DataFrame, regime: pd.Series, underlyings: list[str] | None = None) -> pd.DataFrame:
    """Long table (date, underlying): trend direction, age, distance to MA, vol, and realised outcomes."""
    rows = []
    for u in (UNDERLYINGS if underlyings is None else underlyings):
        if u not in px:
            continue
        s = px[u].dropna()
        if len(s) < 400:
            continue
        ma = s.rolling(200, min_periods=200).mean()
        up = (s > ma)
        valid = ma.notna()
        lr = np.log(s).diff()
        vol = lr.rolling(63, min_periods=40).std() * np.sqrt(252)
        # episode ids and ages
        chg = (up != up.shift()) | ~valid
        ep = chg.cumsum()
        age = up.groupby(ep).cumcount()
        # remaining days and log move until the episode ends (end = last day of the episode)
        idx = np.arange(len(s))
        end_pos = pd.Series(idx, index=s.index).groupby(ep).transform("max").values
        complete = pd.Series(ep.values, index=s.index).groupby(ep).transform(lambda x: x.index[-1] != s.index[-1]).values
        logp = np.log(s.values)
        rem_days = end_pos - idx
        # the episode ends when the close crosses the average: the move "until the trend ends" is to that close
        rem_ret = logp[np.minimum(end_pos + 1, len(s) - 1)] - logp
        # favourable excursion: highest (uptrend) / lowest (downtrend) close before the episode ends, and when
        ext = np.full(len(s), np.nan)
        t_ext = np.full(len(s), np.nan)
        upv = up.values
        for e_id, grp in pd.Series(idx).groupby(ep.values):
            ii = grp.values
            seg = logp[ii]
            if upv[ii[0]]:
                best = np.maximum.accumulate(seg[::-1])[::-1]
                arg = np.array([k + int(np.argmax(seg[k:])) for k in range(len(seg))])
            else:
                best = np.minimum.accumulate(seg[::-1])[::-1]
                arg = np.array([k + int(np.argmin(seg[k:])) for k in range(len(seg))])
            ext[ii] = best - seg
            t_ext[ii] = arg - np.arange(len(seg))
        f1 = np.full(len(s), np.nan)
        f1[:-H1M] = logp[H1M:] - logp[:-H1M]
        realized_var_1m = (lr ** 2).rolling(H1M).sum().shift(-H1M).values
        df = pd.DataFrame(dict(date=s.index, underlying=u, up=up.values, age=age.values, dist=(s / ma - 1).values,
                               vol=vol.values, rem_days=rem_days, rem_ret=rem_ret, fwd1m=f1, ext=ext, t_ext=t_ext,
                               rv1m=realized_var_1m, complete=complete, valid=valid.values))
        rows.append(df[df.valid & df.vol.notna()])
    st = pd.concat(rows, ignore_index=True)
    st["regime"] = regime.reindex(st["date"]).values
    st["age_bin"] = pd.cut(st["age"], AGE_BINS, right=False, labels=AGE_LABELS)
    st["z_rem"] = st["rem_ret"] / st["vol"]
    st["z_ext"] = st["ext"].abs() / st["vol"]
    st["z1m"] = st["fwd1m"] / st["vol"]
    return st


def matched(hist: pd.DataFrame, up: bool, age_bin, regime: str, min_n: int = 400) -> pd.DataFrame:
    """Past situations like this one; relax the regime, then the age, if there are too few."""
    h = hist[hist["up"] == up]
    for cond in ((h["age_bin"] == age_bin) & (h["regime"] == regime), h["age_bin"] == age_bin, slice(None)):
        m = h[cond]
        if len(m) >= min_n:
            return m
    return h


def product_log_return(r_idx, L, sigma, days, rf):
    t = days / 252
    return L * r_idx - 0.5 * L * (L - 1) * sigma ** 2 * t - (L - 1) * rf * t - FEE * t


def product_row(p: str, meta: dict, s, hist: pd.DataFrame, hist_rem: pd.DataFrame, reg: str, r_f: float,
                price: float) -> dict:
    """One product's screen row: s = its underlying's state today (a row of states()), hist / hist_rem = the pooled
    past situations whose outcomes are known, meta = underlying, name, asset_class, leverage, wrapper."""
    u, L = meta["underlying"], meta["leverage"]
    favourable = bool(s.up) if L > 0 else not bool(s.up)
    m_rem = matched(hist_rem, bool(s.up), s.age_bin, reg)
    m_1m = matched(hist, bool(s.up), s.age_bin, reg)
    sig = float(s.vol)
    qe = np.nanpercentile(m_rem["z_ext"], [25, 50, 75])          # size of the further move in the trend direction
    qt = np.nanpercentile(m_rem["t_ext"], [25, 50, 75])          # days until the peak / trough
    sgn = 1.0 if s.up else -1.0
    exit_move = np.log1p(-float(s.dist) / (1 + float(s.dist)))    # index back to its 200-day average
    cont = {k: (sgn * z * sig, d) for k, z, d in (("weak", qe[0], qt[0]), ("base", qe[1], qt[1]),
                                                  ("strong", qe[2], qt[2]))}
    brk = (exit_move, 5)
    P = lambda mv: product_log_return(mv[0], L, sig, max(mv[1], 1), r_f)                   # noqa: E731
    if favourable:      # the trend works for this product: bull = strong continuation, bear = trend breaks
        scen = {"bull": (P(cont["strong"]), cont["strong"][1]), "base": (P(cont["base"]), cont["base"][1]),
                "bear": (P(brk), brk[1])}
    else:               # the trend works against it: bull = the trend flips, bear = strong continuation
        scen = {"bull": (P(brk), brk[1]), "base": (P(cont["base"]), cont["base"][1]),
                "bear": (P(cont["strong"]), cont["strong"][1])}
    # one-month expected return from the matched history (realised variance for the decay term)
    r1 = m_1m["z1m"].values * sig
    var1 = m_1m["rv1m"].values / np.maximum(m_1m["vol"].values ** 2, 1e-6) * sig ** 2   # scaled realised var
    prod1 = L * r1 - 0.5 * L * (L - 1) * var1 - ((L - 1) * r_f + FEE) * H1M / 252
    prod1 = prod1[np.isfinite(prod1)]
    exp1m = float(np.mean(np.expm1(prod1))) if len(prod1) else np.nan
    p_up = float(np.mean(prod1 > 0)) if len(prod1) else np.nan
    bear1m = float(np.expm1(np.nanpercentile(prod1, 25))) if len(prod1) else np.nan
    bull1m = float(np.expm1(np.nanpercentile(prod1, 75))) if len(prod1) else np.nan
    sd1m = float(np.std(np.expm1(prod1))) if len(prod1) else np.nan
    exit_price = price * np.exp(P(brk)) if price == price else np.nan
    surv = lambda k: float(np.mean(m_rem["rem_days"] >= k))                            # noqa: E731
    return dict(
        ticker=p, underlying=u, name=meta["name"], asset_class=meta["asset_class"], leverage=L,
        wrapper=meta["wrapper"], price=price, trend="up" if s.up else "down", favourable=favourable,
        trend_age_days=int(s.age), index_vs_200d=float(s.dist), index_vol=sig, regime=reg,
        exp_1m=exp1m, p_up_1m=p_up, bear_1m=bear1m, bull_1m=bull1m,
        target_bear=price * np.exp(scen["bear"][0]), target_base=price * np.exp(scen["base"][0]),
        target_bull=price * np.exp(scen["bull"][0]),
        days_bear=int(scen["bear"][1]), days_base=int(scen["base"][1]), days_bull=int(scen["bull"][1]),
        trend_alive_1m=surv(21), trend_alive_3m=surv(63), trend_flip_price=exit_price,
        index_move_base=float(np.expm1(cont["base"][0])), index_move_bull=float(np.expm1(cont["strong"][0])),
        matched_days=len(m_rem), vol_1m=sd1m,
        score=(exp1m / max(sd1m, 0.01)) if exp1m == exp1m else np.nan)


def screen(data: dict | None = None, asof=None, hist_until=None, price_now: pd.Series | None = None) -> pd.DataFrame:
    data = data or load()
    px, rf, regime = data["px"], data["rf"], data["regime"]
    st = data.get("_states") if data.get("_states") is not None else states(px, regime)
    asof = pd.Timestamp(asof) if asof is not None else st["date"].max()
    cut = pd.Timestamp(hist_until) if hist_until is not None else asof
    # only outcomes fully known before `cut`
    hist = st[(st["date"] + pd.Timedelta(days=45) < cut)]
    hist_rem = hist[hist["complete"] & ((hist["date"] + pd.to_timedelta(hist["rem_days"] * 1.45, unit="D")) < cut)]
    now = st[st["date"] == asof].set_index("underlying")
    reg = str(regime.get(asof, "unknown"))
    r_f = float(rf.get(asof, 0.03))
    out = []
    for p, meta in PRODUCTS.items():
        u = meta["underlying"]
        if u not in now.index:
            continue
        if price_now is not None and p in price_now and price_now.get(p) == price_now.get(p):
            price = float(price_now.get(p))
        else:
            price = float(px[p].get(asof, np.nan)) if p in px else np.nan
        out.append(product_row(p, meta, now.loc[u], hist, hist_rem, reg, r_f, price))
    df = pd.DataFrame(out).sort_values("score", ascending=False).reset_index(drop=True)
    # shortlist (validated walk-forward rule): trend-aligned LONG products with a positive expected month, the 5
    # with the least volatile index first (decay grows with volatility squared). Inverse products are ranked and
    # given targets but not shortlisted: in confirmed downtrends they lost money in 86% of months.
    elig = df[(df["exp_1m"] > 0) & df["favourable"] & (df["leverage"] > 0)]
    sl = elig.sort_values(["index_vol", "score"], ascending=[True, False]).index[:5]
    df["shortlist"] = df.index.isin(sl)
    df["note"] = np.where(df["leverage"] < 0, "inverse: decays in bear-market rallies",
                          np.where(~df["favourable"], "against the current trend", ""))
    df = pd.concat([df.loc[sl], df.drop(index=sl)]).reset_index(drop=True)
    df.insert(0, "rank", np.arange(1, len(df) + 1))
    df.attrs["asof"] = str(asof.date())
    return df


def cached_states(data: dict) -> pd.DataFrame:
    """states() depends only on daily closes: cache it per last date (hourly runs then take seconds)."""
    key = str(data["px"].index[-1].date())
    p = _cache(f"states_{key}")
    if p.exists():
        return pd.read_pickle(p)
    st = states(data["px"], data["regime"])
    for old in p.parent.glob("states_*.pkl"):
        old.unlink()
    st.to_pickle(p)
    return st


def run(top: int = 15) -> pd.DataFrame:
    data = load()
    data["_states"] = cached_states(data)
    live = None
    try:
        import yfinance as yf
        live = yf.download(sorted(PRODUCTS), period="2d", interval="1m", progress=False, prepost=True)["Close"].ffill().iloc[-1]
    except Exception:
        pass
    df = screen(data, price_now=live)
    d = ROOT / "letf_screen"
    d.mkdir(parents=True, exist_ok=True)
    df.to_csv(d / "latest.csv", index=False)
    df.to_csv(d / f"{df.attrs['asof']}.csv", index=False)
    cols = ["rank", "ticker", "leverage", "name", "price", "trend", "trend_age_days", "exp_1m", "p_up_1m",
            "target_bear", "target_base", "target_bull", "days_base", "trend_alive_3m", "shortlist"]
    with pd.option_context("display.width", 220, "display.max_columns", 30):
        print(f"Leveraged / inverse ETF screen as of {df.attrs['asof']} (macro regime: {df['regime'].iloc[0]})")
        print(df[cols].head(top).to_string(index=False, float_format=lambda x: f"{x:,.3f}"))
    return df
