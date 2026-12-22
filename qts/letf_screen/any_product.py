"""Screener view for a leveraged / inverse product that is not in the catalog (qts.letf_screen.catalog), e.g. a new
single-stock or theme product such as RAMZ (-2x the Roundhill Memory ETF, DRAM). Used by the dashboard's ticker
lookup; nothing here is traded and the catalog (which strategies use) is unchanged.

Same method as the screener (model.py): the underlying's trend state (above / below its 200-day average, trend age,
63-day volatility) is matched against the pooled history of the catalog's underlyings, and the outcomes are turned
into the product's price with the daily-reset formula. The screener needs about 400 trading days of the underlying.
When the underlying is newer than that (DRAM started in 2026), its earlier history is rebuilt from what it holds
a stand-in that tracked it best while both existed: its holdings today (weighted daily returns) or one of the
screener's index ETFs (SOXX, QQQ, ...), scaled to the underlying's own volatility, then the underlying's real returns
from its first day. Tracking is measured on weekly returns (holdings in Korea close hours before New York); the
stand-in must reach a weekly correlation of 0.5 over 8+ weeks. The result says how the history was built.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MIN_DAYS = 400              # model.states() skips underlyings with less history
MIN_OVERLAP, MIN_CORR = 40, 0.5        # days of the underlying itself; weekly correlation


def _yahoo_closes(tickers: list[str]) -> pd.DataFrame:
    import yfinance as yf
    d = yf.download(sorted(set(tickers)), period="max", auto_adjust=True, progress=False)["Close"]
    if isinstance(d, pd.Series):
        d = d.to_frame(tickers[0])
    return d.sort_index()


def _fund_holdings(u: str) -> list[dict]:
    from ..gui.funds import _is_cashlike, holdings
    return [h for h in (holdings(u).get("holdings") or []) if not _is_cashlike(h)]


def _alternates(t: str) -> list[str]:
    """Korean holdings come from Yahoo with either suffix (005930.KQ for a KOSPI stock): try both."""
    if t.endswith(".KQ"):
        return [t, t[:-3] + ".KS"]
    if t.endswith(".KS"):
        return [t, t[:-3] + ".KQ"]
    return [t]


def _weekly(r: pd.Series) -> pd.Series:
    """Weekly returns from daily ones (markets that close at different hours, e.g. Korea vs New York, line up)."""
    return np.expm1(np.log1p(r).resample("W-FRI").sum(min_count=1)).dropna()


def _basket(H: list[dict], fetch, min_days: int) -> tuple[pd.Series | None, list[dict]]:
    """Weighted daily return of the holdings that have enough history (weights renormalised each day)."""
    want = [a for h in H for a in _alternates(str(h["ticker"]))]
    hp = fetch(want)
    cols, w, used = {}, {}, []
    for h in H:
        for a in _alternates(str(h["ticker"])):
            if a in hp and hp[a].notna().sum() > min_days:
                cols[a], w[a] = hp[a], float(h["weight"])
                used.append(dict(ticker=a, name=h.get("name", ""), weight=float(h["weight"])))
                break
    if not cols:
        return None, used
    P = pd.DataFrame(cols)
    P = P[P.index.day_of_week < 5].sort_index().ffill()
    R = P.pct_change(fill_method=None)
    W = pd.Series(w)
    b = (R.fillna(0) * W).sum(axis=1) / (R.notna() * W).sum(axis=1).replace(0, np.nan)
    return b.dropna(), used


def underlying_history(u: str, fetch=None, holdings=None, proxies: pd.DataFrame | None = None,
                       min_days: int = MIN_DAYS) -> tuple[pd.Series | None, dict]:
    """(daily closes of u, long enough for the screener, or None; how they were built). proxies = closes of index
    ETFs (the screener's underlyings) that may stand in for u's early history when its holdings track it worse."""
    fetch = fetch or _yahoo_closes
    holdings = holdings or _fund_holdings
    px = fetch([u])
    s = px[u].dropna() if u in px else pd.Series(dtype=float)
    s = s[s.index.day_of_week < 5]
    info = dict(source="own history", own_days=int(len(s)), first=str(s.index[0].date()) if len(s) else None)
    if len(s) >= min_days:
        return s, info
    if len(s) < MIN_OVERLAP:
        return None, info | dict(why=f"{u} has only {len(s)} days of prices")
    cands: dict[str, pd.Series] = {}
    try:
        H = [h for h in holdings(u) if h.get("ticker") and (h.get("weight") or 0) > 0]
        if H:
            b, used = _basket(H, fetch, min_days)
            if b is not None:
                cands["its holdings"] = b
                info["basket"] = used
    except Exception as e:
        info["holdings_error"] = str(e)
    for c in (proxies.columns if proxies is not None else []):
        x = proxies[c].dropna()
        if c != u and len(x) > min_days:
            cands[c] = x[x.index.day_of_week < 5].pct_change().dropna()
    ru = s.pct_change().dropna()
    wu = _weekly(ru)
    fits = []
    for k, r in cands.items():
        both = pd.concat([wu, _weekly(r)], axis=1, join="inner").dropna()
        if len(both) >= MIN_OVERLAP // 5:
            fits.append((float(both.corr().iloc[0, 1]), k, len(both)))
    fits.sort(reverse=True)
    info["proxy_fits"] = [dict(proxy=k, weekly_corr=round(c, 3), weeks=n) for c, k, n in fits[:5]]
    if not fits or not fits[0][0] >= MIN_CORR:
        best = f" (best: {fits[0][1]}, weekly correlation {fits[0][0]:.2f})" if fits else ""
        return None, info | dict(why=f"{u} has only {len(s)} days of prices and nothing tracks it closely enough to "
                                     f"rebuild its earlier history{best}")
    corr, k, weeks = fits[0]
    r = cands[k]
    both = pd.concat([ru, r], axis=1, join="inner").dropna()
    scale = float(both.iloc[:, 0].std() / both.iloc[:, 1].std()) if len(both) > 5 and both.iloc[:, 1].std() > 0 else 1.0
    r = pd.concat([r[r.index <= s.index[0]] * scale, ru])          # ru starts the day after s[0]
    r = r[~r.index.duplicated(keep="last")].sort_index()
    logp = np.log1p(r).cumsum()
    out = pd.Series(np.exp(logp - logp.iloc[-1]) * float(s.iloc[-1]), index=r.index)    # ends at u's last close
    if len(out) < min_days:
        return None, info | dict(why=f"even with {k} before {info['first']}, {u} has only {len(out)} days")
    return out, info | dict(source=f"before {info['first']}: {k} (weekly correlation {corr:.2f} over {weeks} weeks, "
                                   f"scaled x{scale:.2f} to {u}'s volatility)", proxy=k, corr=round(corr, 3),
                            scale=round(scale, 3), days=int(len(out)))


def score_product(ticker: str, underlying: str, leverage: float, name: str = "", wrapper: str = "ETF",
                  data: dict | None = None, fetch=None, holdings=None) -> dict:
    """The screener's row for any leveraged product: trend, 1-month expectation, bear / base / bull targets, and
    where its score would rank in the latest screen. {"ok": False, "why": ...} when it cannot be scored."""
    from . import model as M
    fetch = fetch or _yahoo_closes
    t, u, L = ticker.upper(), underlying, float(leverage)
    if data is None:
        data = M.load(max_age_h=24 * 14)                  # the pooled history; days old is fine for matching
    hist_all = data.get("_states") if data.get("_states") is not None else M.cached_states(data)
    from .catalog import UNDERLYINGS
    prox = data["px"][[c for c in UNDERLYINGS if c in data["px"]]]
    s, info = underlying_history(u, fetch=fetch, holdings=holdings, proxies=prox)
    if s is None:
        return dict(ok=False, ticker=t, underlying=u, leverage=L, why=info.get("why", ""), history=info)
    regime = data["regime"]
    reg_s = regime.reindex(s.index, method="ffill")
    st = M.states(pd.DataFrame({u: s}), reg_s, [u])
    if st.empty:
        return dict(ok=False, ticker=t, underlying=u, leverage=L, why="no trend state for the underlying",
                    history=info)
    now = st.iloc[-1]
    asof = pd.Timestamp(now["date"])
    hist = hist_all[hist_all["date"] + pd.Timedelta(days=45) < asof]
    hist_rem = hist[hist["complete"] & ((hist["date"] + pd.to_timedelta(hist["rem_days"] * 1.45, unit="D")) < asof)]
    reg = str(now["regime"]) if isinstance(now["regime"], str) else "unknown"
    rf = data["rf"]
    r_f = float(rf.reindex([asof], method="ffill").iloc[0]) if len(rf) else 0.03
    r_f = r_f if r_f == r_f else 0.03
    try:
        pp = fetch([t])
        ps = pp[t].dropna() if t in pp else pd.Series(dtype=float)
    except Exception:
        ps = pd.Series(dtype=float)
    price = float(ps.iloc[-1]) if len(ps) else float("nan")
    meta = dict(underlying=u, name=name or t, asset_class="", leverage=L, wrapper=wrapper)
    row = M.product_row(t, meta, now, hist, hist_rem, reg, r_f, price)
    row |= dict(ok=True, asof=str(asof.date()), price_date=str(ps.index[-1].date()) if len(ps) else None,
                history=info, note=("inverse: decays in bear-market rallies" if L < 0 else
                                    "" if row["favourable"] else "against the current trend"))
    try:
        lat = pd.read_csv(M.ROOT / "letf_screen" / "latest.csv")
        sc = lat["score"].dropna()
        if row["score"] == row["score"] and len(sc):
            row["would_rank"], row["of"] = int((sc > row["score"]).sum()) + 1, int(len(lat)) + 1
    except Exception:
        pass
    return row
