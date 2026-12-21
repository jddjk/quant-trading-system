"""Signal lab: combine stock signals by hand and see whether the mix predicts returns (no Streamlit here).

Signals are date x ticker frames. Each is normalised across stocks on every date (rank or z-score), multiplied by
the user's weight and averaged into a composite. What is measured, all cross-sectional (stock against stock on the
same day, like the models):
* information coefficient (IC): rank correlation between the signal and the next H-day return, per date;
  mean, IR, hit rate and a t-stat that accounts for overlapping H-day windows (n / H independent dates);
* decay: mean IC for horizons 1..60 days;
* quantile spread: average H-day return of each signal quintile, on non-overlapping dates, and the top-minus-bottom
  quintile's growth of $1 (no fees, close to close);
* how signals relate: pooled rank correlation between every pair of signals, and a two-signal grid
  (mean forward return by quintile of A x quintile of B);
* fitted weights: IC-weighted or max-IR weights fit on the first part of history and tested on the rest.

Returns are close to close (the models trade the next open); treat in-sample numbers as optimistic.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MIN_NAMES = 15                  # fewest stocks a date needs for a cross-sectional statistic

DESC: dict[str, tuple[str, str]] = {
    # group, description
    "ret5": ("momentum", "5-day return"), "ret21": ("momentum", "1-month return"),
    "ret63": ("momentum", "3-month return"), "ret126": ("momentum", "6-month return"),
    "mom12_1": ("momentum", "12-1 month momentum (skips the last month)"),
    "hi52_prox": ("momentum", "distance below the 52-week high"),
    "rs_qqq63": ("momentum", "3-month return minus QQQ's"), "rs_group63": ("momentum", "3-month return minus its theme's"),
    "group_mom63": ("momentum", "its theme's 3-month return"), "group_z21": ("momentum", "1-month return z-score in its theme"),
    "align_A": ("trend", "multi-timeframe trend alignment (-1..1)"),
    "ema9_dist": ("trend", "distance from 9-day EMA (ATRs)"), "ema21_dist": ("trend", "distance from 21-day EMA"),
    "ema50_dist": ("trend", "distance from 50-day EMA"), "ema200_dist": ("trend", "distance from 200-day EMA"),
    "w_ema10_dist": ("trend", "distance from 10-week EMA"), "w_ema30_dist": ("trend", "distance from 30-week EMA"),
    "macd_hist": ("trend", "MACD histogram (ATRs)"), "macd_slope": ("trend", "MACD histogram change"),
    "macd_accel": ("trend", "MACD histogram acceleration"), "adx": ("trend", "ADX trend strength"),
    "di_spread": ("trend", "+DI minus -DI"),
    "rsi14": ("oscillator", "RSI 14"), "w_rsi": ("oscillator", "weekly RSI"), "bb_pctb": ("oscillator", "Bollinger %B"),
    "mfi": ("oscillator", "money flow index"), "rev5": ("oscillator", "5-day reversal (minus 5-day return)"),
    "vol20": ("risk", "20-day volatility"), "vol60": ("risk", "60-day volatility"),
    "vol_ratio": ("risk", "20-day / 60-day volatility"), "var_ratio": ("risk", "variance ratio (trendiness)"),
    "beta": ("risk", "beta to SPY (6 months)"), "bb_width": ("risk", "Bollinger band width"),
    "squeeze": ("risk", "Bollinger inside Keltner (share of last 5 days)"),
    "squeeze_release": ("risk", "squeeze just released"), "max_ret21": ("risk", "largest daily gain in a month (lottery)"),
    "skew63": ("risk", "3-month return skewness"),
    "rvol": ("volume", "volume / 20-day average"), "rvol5": ("volume", "5-day / 60-day volume"),
    "obv_slope": ("volume", "on-balance-volume trend"), "cmf": ("volume", "Chaikin money flow"),
    "dollar_vol": ("volume", "log 20-day dollar volume (size / liquidity)"),
    "illiq": ("volume", "Amihud illiquidity (|return| per $ traded)"),
}

CUSTOM_KINDS = {
    "return over N days": "price change over the last N days",
    "distance from N-day average": "price / N-day moving average - 1",
    "N-day volatility": "standard deviation of daily returns over N days",
    "volume: N-day vs M-day average": "average volume over N days / over M days",
    "N-day high proximity": "price / highest close of N days - 1",
    "N-day reversal": "minus the return over N days (buy losers)",
}


# ---------------------------------------------------------------------------------------------- signals
def cv_features(c: pd.DataFrame, v: pd.DataFrame | None, mkt: pd.Series | None = None) -> dict[str, pd.DataFrame]:
    """Signals that need only closes (and volume): usable for any universe."""
    from qts.features import indicators as ind
    lr = np.log(c).diff()
    f: dict[str, pd.DataFrame] = {}
    for n in (5, 21, 63, 126):
        f[f"ret{n}"] = c / c.shift(n) - 1
    f["rev5"] = -f["ret5"]
    f["mom12_1"] = c.shift(21) / c.shift(252) - 1
    f["hi52_prox"] = c / c.rolling(252, min_periods=200).max() - 1
    for n in (21, 50, 200):
        f[f"ema{n}_dist"] = c / ind.ema(c, n) - 1
    f["rsi14"] = ind.rsi(c)
    f["vol20"], f["vol60"] = lr.rolling(20).std(), lr.rolling(60).std()
    f["vol_ratio"] = f["vol20"] / f["vol60"]
    f["max_ret21"] = lr.rolling(21).max()
    f["skew63"] = lr.rolling(63).skew()
    if mkt is not None:
        f["beta"] = ind.rolling_beta(lr, np.log(mkt.reindex(c.index)).diff())
    if v is not None:
        v = v.where(v > 0)
        f["rvol"] = v / v.rolling(20).mean()
        f["rvol5"] = v.rolling(5).mean() / v.rolling(60).mean()
        dv = (c * v)
        f["dollar_vol"] = np.log(dv.rolling(20).mean())
        f["illiq"] = np.log((lr.abs() / dv).rolling(21).mean() * 1e9)
        ob = ind.obv(c, v.fillna(0))
        f["obv_slope"] = (ob - ob.shift(20)) / v.rolling(20).sum()
    return f


def custom(kind: str, c: pd.DataFrame, v: pd.DataFrame | None, n: int, m: int = 60) -> pd.DataFrame:
    n, m = max(int(n), 1), max(int(m), 2)
    if kind == "return over N days":
        return c / c.shift(n) - 1
    if kind == "N-day reversal":
        return -(c / c.shift(n) - 1)
    if kind == "distance from N-day average":
        return c / c.rolling(n, min_periods=max(2, n * 3 // 4)).mean() - 1
    if kind == "N-day volatility":
        return np.log(c).diff().rolling(max(n, 2)).std()
    if kind == "N-day high proximity":
        return c / c.rolling(n, min_periods=max(2, n * 3 // 4)).max() - 1
    if kind == "volume: N-day vs M-day average":
        if v is None:
            raise ValueError("this universe has no volume")
        v = v.where(v > 0)
        return v.rolling(n).mean() / v.rolling(m).mean()
    raise ValueError(f"unknown signal kind {kind}")


def smooth(x: pd.DataFrame, n: int) -> pd.DataFrame:
    return x if n <= 1 else x.rolling(int(n), min_periods=1).mean()


# ---------------------------------------------------------------------------------------------- maths
def xs_norm(x: pd.DataFrame, how: str = "rank") -> pd.DataFrame:
    """Normalise across stocks on each date: 'rank' -> -0.5..0.5, 'z' -> z-score clipped at 3."""
    x = x.replace([np.inf, -np.inf], np.nan)
    if how == "rank":
        return x.rank(axis=1, pct=True) - 0.5
    mu, sd = x.mean(axis=1), x.std(axis=1).replace(0, np.nan)
    return x.sub(mu, axis=0).div(sd, axis=0).clip(-3, 3)


def composite(sigs: dict[str, pd.DataFrame], weights: dict[str, float], how: str = "rank") -> pd.DataFrame:
    """Weighted average of normalised signals (a stock missing a signal is scored on the rest)."""
    num = den = None
    for k, w in weights.items():
        if not w or k not in sigs:
            continue
        z = xs_norm(sigs[k], how)
        a = z * w
        d = z.notna() * abs(w)
        num = a.fillna(0) if num is None else num.add(a.fillna(0), fill_value=0)
        den = d if den is None else den.add(d, fill_value=0)
    if num is None:
        raise ValueError("give at least one signal a non-zero weight")
    return (num / den.where(den > 0)).where(den > 0)


def fwd_returns(c: pd.DataFrame, h: int) -> pd.DataFrame:
    return c.shift(-h) / c - 1


def _row_rank_corr(a: pd.DataFrame, b: pd.DataFrame) -> pd.Series:
    m = a.notna() & b.notna()
    ra = a.where(m).rank(axis=1)
    rb = b.where(m).rank(axis=1)
    ra = ra.sub(ra.mean(axis=1), axis=0)
    rb = rb.sub(rb.mean(axis=1), axis=0)
    num = (ra * rb).sum(axis=1)
    den = np.sqrt((ra ** 2).sum(axis=1) * (rb ** 2).sum(axis=1))
    out = num / den.replace(0, np.nan)
    return out.where(m.sum(axis=1) >= MIN_NAMES)


def ic_series(sig: pd.DataFrame, fwd: pd.DataFrame) -> pd.Series:
    """Daily cross-sectional rank IC (Spearman) between a signal and forward returns."""
    sig, fwd = sig.align(fwd, join="inner")
    return _row_rank_corr(sig, fwd).dropna()


def ic_stats(ic: pd.Series, h: int, step: int = 1) -> dict:
    """Mean IC, its spread, IR (per H-day period and annualised), a t-stat counting only n * step / h
    independent observations (H-day windows overlap), and the share of dates with a positive IC."""
    ic = ic.dropna()
    n = len(ic)
    if n < 20:
        return dict(n=n, mean=np.nan, std=np.nan, ir=np.nan, ir_ann=np.nan, t=np.nan, hit=np.nan)
    mu, sd = float(ic.mean()), float(ic.std())
    n_ind = max(min(n, n * step / max(h, 1)), 1)
    return dict(n=n, mean=mu, std=sd, ir=mu / sd if sd else np.nan,
                ir_ann=float(mu / sd * np.sqrt(252 / max(h, 1))) if sd else np.nan,
                t=float(mu / sd * np.sqrt(n_ind)) if sd else np.nan, hit=float((ic > 0).mean()))


def decay(sig: pd.DataFrame, c: pd.DataFrame, horizons=(1, 2, 5, 10, 20, 40, 60), every: int = 5) -> pd.DataFrame:
    """Mean IC by forward horizon (every `every`-th date, for speed)."""
    rows = []
    s = sig.iloc[::every]
    for h in horizons:
        ic = ic_series(s, fwd_returns(c, h).reindex(s.index))
        st = ic_stats(ic, h, every)
        rows.append(dict(horizon=h, mean_ic=st["mean"], t=st["t"]))
    return pd.DataFrame(rows)


def quantiles(sig: pd.DataFrame, fwd: pd.DataFrame, h: int, q: int = 5) -> tuple[pd.DataFrame, pd.Series]:
    """Mean forward return by signal quantile on non-overlapping dates, and the top-minus-bottom growth of $1."""
    sig, fwd = sig.align(fwd, join="inner")
    dates = sig.index[::max(h, 1)]
    rows = {}
    for d in dates:
        s, r = sig.loc[d], fwd.loc[d]
        m = s.notna() & r.notna()
        if m.sum() < max(MIN_NAMES, q * 3):
            continue
        b = pd.qcut(s[m].rank(method="first"), q, labels=False) + 1
        rows[d] = r[m].groupby(b).mean()
    if not rows:
        return pd.DataFrame(), pd.Series(dtype=float)
    Q = pd.DataFrame(rows).T.sort_index()
    ls = (Q[q] - Q[1]).fillna(0)
    curve = (1 + ls).cumprod()
    summ = pd.DataFrame({"quantile": Q.columns, "mean_return": Q.mean().values,
                         "vs_average": (Q.sub(Q.mean(axis=1), axis=0)).mean().values,
                         "hit_rate": (Q.gt(Q.mean(axis=1), axis=0)).mean().values})
    return summ, curve


def signal_corr(sigs: dict[str, pd.DataFrame], every: int = 5) -> pd.DataFrame:
    """Pooled cross-sectional rank correlation between every pair of signals."""
    long = {}
    for k, x in sigs.items():
        r = x.iloc[::every].rank(axis=1, pct=True)
        long[k] = r.stack()
    return pd.DataFrame(long).corr()


def two_way(a: pd.DataFrame, b: pd.DataFrame, fwd: pd.DataFrame, h: int, q: int = 5) -> pd.DataFrame:
    """Mean forward return (vs the date's average) for each quantile of A x quantile of B."""
    dates = a.index.intersection(b.index).intersection(fwd.index)[::max(h, 1)]
    parts = []
    for d in dates:
        x, y, r = a.loc[d], b.loc[d], fwd.loc[d]
        m = x.notna() & y.notna() & r.notna()
        if m.sum() < max(MIN_NAMES, q * q):
            continue
        qa = pd.qcut(x[m].rank(method="first"), q, labels=False) + 1
        qb = pd.qcut(y[m].rank(method="first"), q, labels=False) + 1
        parts.append(pd.DataFrame({"qa": qa, "qb": qb, "r": r[m] - r[m].mean()}))
    if not parts:
        return pd.DataFrame(columns=["qa", "qb", "r", "n"])
    P = pd.concat(parts)
    return P.groupby(["qa", "qb"])["r"].agg(r="mean", n="size").reset_index()


def fit_weights(sigs: dict[str, pd.DataFrame], c: pd.DataFrame, h: int, split: float = 0.6,
                method: str = "ic", every: int = 5, how: str = "rank") -> dict:
    """Weights fit on the first `split` of dates and tested on the rest.

    'ic': weight = mean IC. 'max IR': Sigma^-1 mean IC with Sigma the IC covariance, shrunk half-way to its
    diagonal (plain inverse overfits). Weights are scaled so their absolute values sum to 1."""
    fwd = fwd_returns(c, h)
    ics = pd.DataFrame({k: ic_series(x.iloc[::every], fwd.reindex(x.index[::every])) for k, x in sigs.items()})
    ics = ics.dropna(how="all")
    if len(ics) < 40:
        raise ValueError("not enough history to fit weights")
    cut = ics.index[int(len(ics) * split)]
    tr = ics.loc[:cut].fillna(0)
    mu = tr.mean()
    if method == "ic":
        w = mu
    else:
        S = tr.cov()
        S = 0.5 * S + 0.5 * np.diag(np.diag(S))
        try:
            w = pd.Series(np.linalg.solve(S.values + 1e-8 * np.eye(len(S)), mu.values), index=mu.index)
        except np.linalg.LinAlgError:
            w = mu
    w = w / (w.abs().sum() or 1)
    comp = composite(sigs, w.to_dict(), how)
    ic = ic_series(comp.iloc[::every], fwd.reindex(comp.index[::every]))
    ins, oos = ic.loc[:cut], ic.loc[cut:].iloc[1:]
    return dict(weights=w.round(3), split_date=cut, in_sample=ic_stats(ins, h, every),
                out_of_sample=ic_stats(oos, h, every), ic=ic, cut=cut)


def latest(sig: pd.DataFrame, names: int = 15) -> tuple[pd.Series, pd.Series, pd.Timestamp | None]:
    """Highest and lowest scores on the last date with enough values."""
    ok = sig.notna().sum(axis=1) >= MIN_NAMES
    if not ok.any():
        return pd.Series(dtype=float), pd.Series(dtype=float), None
    d = ok[ok].index[-1]
    s = sig.loc[d].dropna().sort_values(ascending=False)
    return s.head(names), s.tail(names).iloc[::-1], d


# ---------------------------------------------------------------------------------------------- universes
def model_universe(max_age_h: float = 24.0) -> dict:
    """The models' 100 stocks with every signal the models use (from the cached market data)."""
    from qts.data.store import load_market_data
    from qts.features.build import stock_features
    md = load_market_data(max_age_h=max_age_h)
    f = {k: v for k, v in stock_features(md).items() if not k.startswith("_")}
    c, v = md.stocks.close, md.stocks.volume
    extra = cv_features(c, v, md.context.close["SPY"])
    for k in ("rev5", "max_ret21", "skew63", "illiq"):
        f[k] = extra[k].where(f["ret5"].notna())
    return dict(close=c, volume=v, signals=f, name="the models' 100 stocks", market=md.context.close["SPY"])


def all_us_universe(years: int = 4, top: int = 1500) -> dict | None:
    """Liquid US common stocks from the local daily price panel (~/QTS/data/stocks/prices): close/volume signals."""
    from qts.research import stock_data as SD
    fs = sorted((SD.DATA / "prices").glob("chunk_*.parquet"))
    if not fs:
        return None
    start = pd.Timestamp.today().normalize() - pd.DateOffset(years=years + 1)
    parts = [pd.read_parquet(f, columns=["date", "ticker", "adj", "close", "volume"],
                             filters=[("date", ">=", start)]) for f in fs]
    P = pd.concat(parts, ignore_index=True)
    P["ticker"] = P["ticker"].astype(str)
    c = P.pivot_table(index="date", columns="ticker", values="adj", aggfunc="last").sort_index()
    v = P.pivot_table(index="date", columns="ticker", values="volume", aggfunc="last").reindex(c.index)
    raw = P.pivot_table(index="date", columns="ticker", values="close", aggfunc="last").reindex(c.index)
    dv = (raw * v).iloc[-60:].mean()
    keep = dv[(raw.iloc[-1] > 3)].sort_values(ascending=False).index[:top]
    c, v = c[keep].astype(float), v[keep].astype(float)
    c = c.where(c > 0)
    mkt = None
    for t in ("SPY", "VOO", "IVV"):
        if t in c:
            mkt = c[t]
    sig = cv_features(c, v, mkt if mkt is not None else c.mean(axis=1))
    return dict(close=c, volume=v, signals=sig, name=f"{len(keep)} most traded US stocks",
                market=mkt, as_of=c.index[-1])
