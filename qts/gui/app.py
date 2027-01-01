"""QTS dashboard (Streamlit).  Start with:  python -m qts gui   (opens http://localhost:8501)

Views of the paper accounts and the real broker account, plus controls: kill switch, arm / disarm, strategy
choice and the hold list. Orders themselves are only sent by the autopilot / `qts broker sync`.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from qts.brokers.policy import POLICIES
from qts.config import PAPER_DIR, ROOT
from qts.gui import ticker_info as TI
from qts.gui import funds as FU
from qts.gui import tickers as TK
from qts.gui import search as SB


def _fresh_modules():
    """Reload dashboard helper modules whose file changed since this server loaded them (after git pull or an
    update the server keeps running; without this, new code in app.py meets old helper modules)."""
    import importlib
    import qts.gui.heatmap, qts.gui.models, qts.gui.research, qts.paper.extra_rank, qts.research.stock_screen, \
        qts.service, qts.desktop, qts.fees, qts.letf_screen.catalog, qts.gui.signal_lab, qts.gui.macro, \
        qts.gui.marketwatch, qts.gui.volstress, qts.gui.panels_market, qts.letf_screen.model, qts.letf_screen.any_product
    for m in (TK, TI, FU, SB, qts.letf_screen.catalog, qts.letf_screen.model, qts.letf_screen.any_product, qts.gui.heatmap, qts.gui.models, qts.gui.research, qts.paper.extra_rank,
              qts.research.stock_screen, qts.service, qts.desktop, qts.fees, qts.gui.signal_lab, qts.gui.macro,
              qts.gui.volstress, qts.gui.marketwatch, qts.gui.panels_market):
        try:
            mt = Path(m.__file__).stat().st_mtime
            if getattr(m, "_qts_mtime", None) != mt:     # unknown (loaded before this check existed) or changed
                importlib.reload(m)
            m._qts_mtime = mt
        except Exception:
            pass


_fresh_modules()
from qts.universe import TICKER_THEME

st.set_page_config(page_title="QTS dashboard", layout="wide")
STATE_DIR, LOG_DIR = ROOT / "broker_state", ROOT / "broker_log"


# ----------------------------------------------------------------------------- data helpers
def accounts() -> list[str]:
    return sorted(d.name for d in PAPER_DIR.iterdir() if (d / "state.json").exists()) if PAPER_DIR.exists() else []


@st.cache_data(ttl=300)
def read_csv(path: str, mtime: float, **kw) -> pd.DataFrame:
    return pd.read_csv(path, **kw)


def csv(p: Path, **kw) -> pd.DataFrame | None:
    return read_csv(str(p), p.stat().st_mtime, **kw) if p.exists() else None


@st.cache_data(ttl=900)
def bench(start: str) -> pd.DataFrame:
    try:
        import yfinance as yf
        d = yf.download(["SPY", "QQQ"], start=start, auto_adjust=True, progress=False)["Close"]
        return d / d.iloc[0]
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=900, show_spinner=False)
def last_prices_n(tickers: tuple, n: int) -> pd.Series:
    """Price change over the last n trading days (Yahoo)."""
    try:
        import yfinance as yf
        d = yf.download(list(tickers), period="3mo", auto_adjust=True, progress=False)["Close"].ffill()
        return (d.iloc[-1] / d.iloc[-1 - n] - 1) if len(d) > n else pd.Series(dtype=float)
    except Exception:
        return pd.Series(dtype=float)


@st.cache_data(ttl=300)
def last_prices(tickers: tuple) -> pd.Series:
    try:
        import yfinance as yf
        d = yf.download(list(tickers), period="5d", auto_adjust=False, progress=False)["Close"]
        if isinstance(d, pd.Series):
            d = d.to_frame(tickers[0])
        return d.ffill().iloc[-1]
    except Exception:
        return pd.Series(dtype=float)


def line(df: pd.DataFrame, y: str = "growth of $1", height: int = 360):
    """Line chart whose y axis fits the data (st.line_chart starts at 0, which flattens NAV curves)."""
    import altair as alt
    d = df.copy()
    d.index.name = "date"
    long = d.reset_index().melt("date", var_name="series", value_name=y).dropna()
    if long.empty:
        return
    ch = alt.Chart(long).mark_line().encode(
        x=alt.X("date:T", title=None), y=alt.Y(f"{y}:Q", scale=alt.Scale(zero=False)),
        color=alt.Color("series:N", legend=alt.Legend(orient="bottom", columns=3, title=None)),
        tooltip=["date:T", "series:N", alt.Tooltip(f"{y}:Q", format=".4f")]).properties(height=height).interactive()
    st.altair_chart(ch, width="stretch")


def pct(x):
    return "" if x is None or pd.isna(x) else f"{x * 100:+.2f}%"


def table(df: pd.DataFrame | None, fmt: dict | None = None, height: int = 520, **kw):
    """Sortable, filterable table; tickers link to TradingView and show the full name on hover."""
    if df is None or not len(df):
        st.caption("no rows")
        return
    st.html(TK.html_table(df, fmt, height=height, **kw), unsafe_allow_javascript=True)


@st.cache_data(ttl=6 * 3600)
def name_map() -> dict:
    return TK.names()


@st.cache_data(ttl=3600)
def stock_screen(mtime: float):
    from qts.research import stock_screen as SS
    return SS.load()


def screen_now():
    from qts.research import stock_screen as SS
    return stock_screen(SS.SCREEN.stat().st_mtime) if SS.SCREEN.exists() else None


def ui_theme() -> str:
    try:
        return st.context.theme.type or "dark"
    except Exception:
        return "dark"


SCREEN_FMT = {"mcap $B": "{:,.1f}", "close": "{:,.2f}", "EBIT/EV": "{:.1%}", "FCF yield": "{:.1%}",
              "E/P": "{:.1%}", "B/M": "{:.2f}", "value pct": "{:.0%}", "quality pct": "{:.0%}",
              "momentum pct": "{:.0%}", "F-score": "{:.0f}", "Z''": "{:.1f}", "12-1m return": "{:+.0%}",
              "warning signs": "{:.0f}"}


def screen_view(s: pd.DataFrame) -> pd.DataFrame:
    v = s.assign(**{"mcap $B": s["mcap"] / 1e9})
    return v[["rank", "ticker", "company", "sector", "verdict", "mcap $B", "close", "ebit_ev", "fcf_p", "e_p", "b_m",
              "value_pct", "quality_pct", "momentum_pct", "f_score", "z2", "mom", "trap", "warning_signs",
              "reasons"]].rename(columns={
        "ebit_ev": "EBIT/EV", "fcf_p": "FCF yield", "e_p": "E/P", "b_m": "B/M", "value_pct": "value pct",
        "quality_pct": "quality pct", "momentum_pct": "momentum pct", "f_score": "F-score", "z2": "Z''",
        "mom": "12-1m return", "trap": "warning signs", "warning_signs": "which"})


@st.cache_data(ttl=3600, show_spinner=False)
def model_ranks(t: str, stamp: float) -> pd.DataFrame:
    px = last_prices((t,))
    return TI.model_ranks(t, float(px.get(t)) if t in px and pd.notna(px.get(t)) else None)


def _extra_models(first: str | None = None) -> list[str]:
    """Every strategy that ranks stocks: the selected account first, then the background runner's models."""
    from qts.service import models as _m
    have = [s for s in TI.strategies_with_rankings() if s in set(accounts())] or accs
    order = ([first] if first else []) + _m() + have
    return [s for s in dict.fromkeys(order) if s in have]


def all_ranks(t: str) -> tuple[pd.DataFrame, str, dict | None]:
    """Every model's rank and price levels for t: from the lists (kind 'list') or the what-if scores ('whatif')."""
    mr = model_ranks(t, TI.rankings_stamp())
    mr = mr.dropna(subset=["rank"]) if "rank" in mr else mr
    if len(mr):
        return mr, "list", None
    X, meta = TI.extra_ranks(t)
    if len(X) and "found" in X:
        X = X[X["found"] == True].copy()
        if len(X):
            X["verdict"] = [TI.outside_verdict(r, w) for r, w in zip(X["rank"], X["weight"])]
            X = X.rename(columns={"signals": "why"})
    return X, "whatif", meta


RANK_COLS = {"strategy": "strategy", "rank": "rank", "alpha": "score", "p_top": "P(top 20%)",
             "p_bottom": "P(bottom 20%)", "expected_20d": "E[20d return]", "price": "price", "target_20d": "20d target",
             "good_case_20d": "good case", "bad_case_20d": "bad case", "weight": "would hold", "verdict": "verdict"}


def rank_table(df: pd.DataFrame, acct_name: str, height: int | None = None, kind: str = "list"):
    """All models' rank, score, probabilities and price levels; the selected account's row first."""
    d = df.copy()
    d["_o"] = (d["strategy"] != acct_name).astype(int)
    d = d.sort_values(["_o", "rank"])
    d["rank"] = d["rank"].map(lambda r: f"{r:.0f}") + " / " + d["of"].map(lambda o: f"{o:.0f}")
    labels = RANK_COLS | ({"weight": "weight if listed"} if kind == "whatif" else {})
    cols = [c for c in labels if c in d and not (c == "alpha" and d[c].isna().all())]
    st.dataframe(d[cols].style.format({"alpha": "{:+.4f}", "p_top": "{:.0%}", "p_bottom": "{:.0%}",
                                       "expected_20d": "{:+.1%}",
                                       "price": "${:,.2f}", "target_20d": "${:,.2f}", "good_case_20d": "${:,.2f}",
                                       "bad_case_20d": "${:,.2f}", "weight": "{:.1%}"}, na_rep="-"),
                 hide_index=True, width="stretch", height=height or min(38 + 35 * len(d), 460),
                 column_config=labels)


def rank_summary(df: pd.DataFrame, kind: str, acct_name: str):
    """The selected account's rank and 20-day target as metrics (all models are in the table below)."""
    r0 = df[df["strategy"] == acct_name]
    r = (r0 if len(r0) else df.sort_values("rank")).iloc[0]
    parts = [f"Rank **{r['rank']:.0f} / {r['of']:.0f}**" + (" (what-if)" if kind == "whatif" else "")]
    if pd.notna(r.get("target_20d")) and pd.notna(r.get("price")):
        parts.append(f"20-day target **\\${r['target_20d']:,.2f}** ({r['target_20d'] / r['price'] - 1:+.1%} from "
                     f"\\${r['price']:,.2f})")
        if pd.notna(r.get("good_case_20d")) and pd.notna(r.get("bad_case_20d")):
            parts.append(f"good / bad case \\${r['good_case_20d']:,.2f} / \\${r['bad_case_20d']:,.2f}")
    parts.append(f"P(top 20%) {r['p_top']:.0%}, P(bottom 20%) {r['p_bottom']:.0%}")
    if kind == "whatif":
        parts.append("**Not in the models' 100-stock list: the accounts never buy it**")
    elif pd.notna(r.get("weight")):
        parts.append(f"would hold **{r['weight']:.1%}**")
    st.markdown("  \n".join(parts))
    st.caption(f"{r['strategy']}: {r.get('verdict', '')}" + (f" · why: {r['why']}" if r.get("why") else ""))


def extra_rank_box(t: str, key: str, acct_name: str):
    """What-if scores for a ticker outside the 100-stock lists: every model, computed in the background (one queued
    low-priority worker), shown model by model as they finish, cached until the next close."""
    from qts.paper import extra_rank as XR
    want = _extra_models(acct_name)
    meta = XR.cached(t)
    fresh = bool(meta) and (pd.Timestamp.now(tz="UTC") - pd.Timestamp(meta["generated"])).total_seconds() < 20 * 3600
    missing = [] if (meta or {}).get("error") else [s for s in want if s not in ((meta or {}).get("strategies") or {})]
    if not XR.running(t) and (not fresh or missing) and st.session_state.get(f"xr-auto-{t}") is None:
        st.session_state[f"xr-auto-{t}"] = XR.start_background(t, want if not fresh else missing)

    @st.fragment(run_every=15)                       # re-reads the cache file only: cheap
    def _view():
        X, _, meta = all_ranks(t)
        busy = XR.running(t)
        if busy:
            pend = (meta or {}).get("pending")
            state = (f"{len(pend)} to go" if pend and XR.started(t) else "queued, starting shortly")
            st.info(f"Scoring {t} with {len(want)} models in the background (low priority, about a minute per "
                    f"model; longer when one needs its periodic refit): {state}. Rows appear as models finish.")
        if meta and meta.get("error"):
            st.caption(f"Model score: {meta['error']}")
            vr = meta.get("vol_range")
            if vr and vr.get("price"):
                st.markdown(f"**No-model 20-day price range for {t}** (from its own {vr['days']} days; 20-day "
                            f"volatility {vr['sigma_20d']:.0%})")
                scenario_table(TI.range_table(vr))
                st.caption("Spread only: the models cannot judge it yet. For a leveraged product the screener's "
                           "scenarios above use its underlying's trend instead.")
        if len(X):
            rank_table(X, acct_name, kind="whatif")
            st.caption(f"What-if scores as of the {meta['as_of']} close: {t} added to each model's 100-stock list "
                       "for one decision (rank among the list plus this stock), with the same price levels as the "
                       "daily preview. The accounts never buy it, so it is not in Candidates or Holdings. "
                       "weight if listed = what the model would give it if it were in the list.")
        for s_, v in ((meta or {}).get("strategies") or {}).items() if not (meta or {}).get("error") else []:
            if not v.get("found"):
                st.caption(f"{s_}: {v.get('why', '')}")
        if not busy and st.button("Recompute now" if meta else "Score it with the models", key=f"xr-go-{key}-{t}"):
            XR.start_background(t, want)
            st.rerun(scope="fragment")
    _view()


def ticker_panel(t: str, acct_name: str, key: str):
    """Chart, ranks and reasons for one ticker from every source the dashboard has."""
    t = t.strip().upper()
    _rr = (lambda: st.rerun(scope="fragment")) if key == "pop" else st.rerun
    nm = name_map().get(t, "")
    S = screen_now()
    sr = TI.screen_row(t, S)
    links = [f"[TradingView chart]({TK.tv_url(t)})", f"[Yahoo Finance]({TK.yahoo_url(t)})"]
    if sr.get("found") and pd.notna(sr.get("cik")):
        links.append(f"[SEC filings]({TK.sec_url(sr['cik'])})")
    st.markdown(f"### {t}" + (f" · {nm}" if nm else "") + "  \n" + " · ".join(links))
    from qts.fees import save_settings as _svw, settings as _sw
    wl = list(_sw().get("watchlist") or [])
    if t in wl:
        if st.button(f"★ Remove {t} from watchlist", key=f"wl-rm-{key}"):
            _svw(watchlist=[x for x in wl if x != t])
            _rr()
    elif st.button(f"☆ Add {t} to watchlist", key=f"wl-add-{key}"):
        _svw(watchlist=wl + [t])
        _rr()
    c1, c2 = st.columns([3, 2])
    with c1:
        from qts.fees import settings as _sc
        components.html(TK.tv_widget(t, ui_theme(), 520, _sc().get("chart_interval", "D")), height=530)
    with c2:
        st.markdown("**Model rank** (1 = most attractive for the next 20 days; every model below the chart)")
        R, R_kind, _ = all_ranks(t)
        if len(R):
            rank_summary(R, R_kind, acct_name)
        else:
            st.caption("Not in the models' 100-stock lists (qts/universe.py), so the accounts never buy it. What "
                       "every model would say if it were in the list is computed below.")
        st.markdown("**All-US stock screen** (value + warning signs; reports/value/VALUE_STOCKS.md)")
        if sr.get("found"):
            m1, m2, m3 = st.columns(3)
            m1.metric("Cheapness rank", f"#{sr['rank']:,.0f}", help=f"of {sr['of']:,.0f} stocks; 1 = cheapest by "
                      "EBIT/EV, FCF yield, earnings yield and book/market")
            m2.metric("Warning signs", f"{sr['trap']:.0f} of 8", help="0-1 = clean; 3+ = value-trap risk")
            m3.metric("Quality pct", f"{sr['quality_pct']:.0%}")
            st.write(f"**{sr['verdict']}** · rank {sr['rank']:,.0f} of {sr['of']:,.0f} · {sr['sector']} · market cap ${sr['mcap'] / 1e9:,.1f}B · "
                     f"data {sr['month']} (10-K period {pd.Timestamp(sr['end']).date()})")
            st.caption(sr["reasons"])
        elif FU.classify(t)["fund"]:
            st.caption("ETF / ETN: the stock screen covers single stocks only; its holdings are listed below.")
        else:
            st.caption(sr["why"])
        with st.spinner(f"Checking {t} against the leveraged-ETF screener..."):
            lr = letf_view(t, _mtime(TI.ROOT / "letf_screen" / "latest.csv"))
        if lr:
            st.markdown(TI.letf_head(lr) + "  (figures below the chart)" * bool(lr.get("ok")))
        pos = TI.positions(t)
        if len(pos):
            st.markdown("**Held in paper accounts:** " + ", ".join(f"{a} ({s:.4g} sh)" for a, s in
                                                                    zip(pos["account"], pos["shares"])))
    if lr and lr.get("ok"):
        letf_box(t, lr)
    if len(R) and R_kind == "list":
        st.markdown(f"**All models: rank, 20-day target and price levels for {t}** (ranked against each model's "
                    "100-stock list)")
        rank_table(R, acct_name)
        st.caption("20d target = price x (1 + expected 20-day return: the model's excess return plus the list's "
                   "typical drift); good case = about the 90th percentile, bad case = the tail loss (CVaR). Rows "
                   "from a decision's candidate list use the latest close. 'would hold' = weight in that account. "
                   + TI.SCORE_NOTE)
    else:
        st.markdown(f"**All models: what-if rank, 20-day target and price levels for {t}**"
                    + (" (an ETF / ETN scored by stock models: read the ranks loosely)" if FU.classify(t)["fund"]
                       else ""))
        extra_rank_box(t, key, acct_name)
    fund_box(t, key)
    F, news = TI.intel(t)
    if len(F) or news:
        st.markdown("**Market intel** (latest hourly report)")
        if news:
            st.write(f"News score {news['score']:+.2f} from {news['n']} articles"
                     + (f" - \"{news['headline']}\"" if news.get("headline") else ""))
        if len(F):
            table(F[[c for c in ("form", "meaning", "tone", "status", "risk_score", "url") if c in F]], height=220,
                  filter_box=False)


def _mtime(p) -> float:
    return p.stat().st_mtime if p.exists() else 0.0


def scenario_table(df: pd.DataFrame, height: int | None = None):
    """Scenario / price / change from now (/ trading days) / what happens, as a compact table."""
    cfg = {"scenario": st.column_config.TextColumn("scenario"),
           "price": st.column_config.NumberColumn("price", format="$%.2f"),
           "vs_now": st.column_config.NumberColumn("vs now", format="%+.1f%%"),
           "days": st.column_config.TextColumn("days", help="about how many trading days"),
           "what": st.column_config.TextColumn("what happens")}
    df = df.assign(vs_now=df["vs_now"] * 100) if "vs_now" in df else df
    if "days" in df:
        df = df.assign(days=[f"{d:.0f}" if d == d and d is not None else "" for d in df["days"]])
    st.dataframe(df, hide_index=True, width="stretch", height=height or (40 + 35 * len(df)),
                 column_config={k: v for k, v in cfg.items() if k in df})


def letf_box(t: str, lr: dict):
    """The leveraged-ETF screener's figures for t: key numbers and price scenarios, side by side."""
    F, S = TI.letf_tables(lr)
    st.markdown(f"**Leveraged-ETF screener: {t}** ({lr.get('leverage', 0):g}x {lr.get('underlying', '')}, "
                f"as of {lr.get('asof') or 'the latest screen'})")
    if len(S):
        scenario_table(S)
    st.dataframe(F.rename(columns={"item": "key figure"}), hide_index=True, width="stretch",
                 height=40 + 35 * len(F))
    h = lr.get("history") or {}
    note = ("Bear / base / bull = the 25th / 50th / 75th percentile of what followed similar past trends (all "
            "screener indexes since 1998), turned into this product's price with its daily-reset decay.")
    if not lr.get("in_screen") and h.get("proxy"):
        note += (f" {lr['underlying']} has prices only since {h.get('first')}, so its earlier history is a stand-in: "
                 f"{h['source']}. Read it as a rough guide.")
    st.caption(note)


@st.cache_data(ttl=3600, show_spinner=False)
def letf_view(t: str, stamp=None) -> dict | None:
    """Screener row for t, computed on the fly for a leveraged product outside the screener's catalog."""
    return TI.letf_any(t)


@st.cache_data(ttl=3600, show_spinner=False)
def fund_info(t: str, ver: float = 0) -> dict:            # ver: the funds module's mtime, so new code re-reads
    return FU.look_through(t)


@st.cache_data(ttl=900, show_spinner=False)
def closes(tickers: tuple, period: str = "6mo") -> pd.DataFrame:
    """Daily closes (Yahoo) for a handful of tickers, not forward-filled (markets close on different days);
    empty when offline."""
    try:
        import yfinance as yf
        d = yf.download(list(tickers), period=period, auto_adjust=True, progress=False)["Close"]
        if isinstance(d, pd.Series):
            d = d.to_frame(tickers[0])
        return d
    except Exception:
        return pd.DataFrame()


def _chg(px: pd.DataFrame, x: str, n: int):
    """x's change over its own last n trading days (each series on its own calendar)."""
    s = px[x].dropna() if x in px else pd.Series(dtype=float)
    return s.iloc[-1] / s.iloc[-1 - n] - 1 if len(s) > n else None


def _go(x: str):
    """Open x as a ticker tab at the top of the page (works inside the popup too)."""
    st.session_state["_goto"] = x
    st.rerun()


def fund_box(t: str, key: str):
    """ETF / ETN / leveraged product: what it tracks and holds, each holding one click from its chart."""
    try:
        with st.spinner(f"Looking up what {t} holds..."):
            f = fund_info(t, getattr(FU, "_qts_mtime", 0))
    except Exception as e:
        st.caption(f"Fund holdings unavailable: {e}")
        return
    if not f.get("fund"):
        return
    L, und, own = f.get("leverage"), f.get("underlying"), f.get("own") or {}
    lev = L is not None and L != 1
    bits = [f.get("wrapper") or "ETF"]
    if lev:
        bits.append(f"{L:g}x daily" + (" (inverse)" if L < 0 else ""))
    if f.get("tracks"):
        bits.append(f"tracks {f['tracks']}")
    if own.get("category"):
        bits.append(own["category"])
    if own.get("family"):
        bits.append(own["family"])
    st.markdown(f"**Fund look-through: what {t} holds** · " + " · ".join(bits))
    warn = []
    if f.get("wrapper") == "ETN":
        warn.append("ETN: an unsecured note from the issuing bank, not a pool of assets; holders can lose money if "
                    "the issuer fails or calls the notes, even when the index rises.")
    if lev:
        warn.append("Daily-reset leverage: over more than a day the return drifts from "
                    f"{L:g}x the underlying (volatility decay); the exposure column is per $1 of {t}.")
    if warn:
        st.caption(" ".join(warn))
    if und:
        if st.button(f"Open the underlying {und} as a tab", key=f"fu-und-{key}-{t}", icon=":material/call_split:",
                     help=f"the underlying {t} follows: {f.get('underlying_name') or und}"):
            _go(und)
        st.caption(f"Underlying: **{und}** {f.get('underlying_name') or ''}" + (f" · {f['note']}" if f.get("und_holdings")
                                                                                  else ""))
    rows = pd.DataFrame(f.get("rows") or [])
    src = (f.get("und_holdings") or own)
    if rows.empty:
        st.caption(("No holdings published for this fund. " + (own.get("description") or "")[:400]).strip())
        return
    rows = rows.sort_values("weight", ascending=False, na_position="last").reset_index(drop=True)
    top = [x for x in rows["ticker"].head(40)]
    px = closes(tuple(sorted(set(top) | {t} | ({und} if und else set()))))
    if len(px) > 22:
        rows["1d"] = rows["ticker"].map(lambda x: _chg(px, x, 1))
        rows["1m"] = rows["ticker"].map(lambda x: _chg(px, x, 21))
    rows["name"] = [n or TK.name_of(x) for x, n in zip(rows["ticker"], rows["name"])]
    cols = ["ticker", "name", "weight"] + (["exposure"] if lev else []) + [c for c in ("1d", "1m") if c in rows]
    n_tot = src.get("n_total") or len(rows)
    if f.get("rows_from") != t and not f.get("und_holdings"):
        st.caption(f"{t} follows a single underlying, **{f.get('rows_from')}** (a stock, coin or index): its exposure "
                   f"per $1 of {t} below. Click the magnifier for its chart, ranks and reasons.")
    else:
        st.caption(f"Holdings of **{f.get('rows_from')}** from {src.get('source', '?')}"
                   + (f", as of {src['as_of']}" if src.get("as_of") else "")
                   + f" · {len(rows)} shown of {n_tot}" + (f" · price changes for the top {len(top)}" if
                                                          len(rows) > len(top) else "")
                   + ". Click a ticker's magnifier for its chart, ranks and reasons.")
    table(rows[cols], fmt={"weight": "{:.2%}", "exposure": "${:+.3f}", "1d": "{:+.2%}", "1m": "{:+.2%}"},
          height=min(420, 60 + 34 * len(rows)), filter_box=len(rows) > 15)
    opts = top[:15]
    pick = st.pills(f"Chart a holding of {f.get('rows_from')} here", opts, key=f"fu-pick-{key}-{t}",
                    selection_mode="single")
    if pick:
        from qts.fees import settings as _scf
        if st.button(f"Open {pick} ({TK.name_of(pick) or pick}) as a tab at the top", key=f"fu-open-{key}-{t}",
                     icon=":material/open_in_new:"):
            _go(pick)
        components.html(TK.tv_widget(pick, ui_theme(), 420, _scf().get("chart_interval", "D")), height=430)
    rel = [x for x in [t, und] + top[:5] if x and x in px and px[x].notna().sum() > 30]
    if len(rel) > 1:
        r3 = px[list(dict.fromkeys(rel))].ffill().iloc[-63:]
        st.markdown(f"**Last 3 months, growth of $1:** {t} vs " + (f"its underlying {und} and " if und and und in rel
                                                                    else "") + "its largest holdings")
        line(r3 / r3.bfill().iloc[0], height=280)
    if src.get("sectors"):
        sec = pd.Series(src["sectors"]).sort_values(ascending=False)
        sec = sec[sec > 0.001]
        if len(sec) > 1:
            st.caption("Sector mix: " + " · ".join(f"{k.replace('_', ' ')} {v:.0%}" for k, v in sec.items()))


# ----------------------------------------------------------------------------- sidebar
st.sidebar.title("QTS")
_names = name_map()
TABS = ["My real account", "Candidates & targets", "Heatmaps", "Market breadth & flows", "Macro", "Signal lab",
        "Leveraged ETF screener", "Market intel",
        "Ticker lookup & rankings", "Simulation overview", "Holdings & reasons", "Orders & trades",
        "Compare accounts", "Forward research", "Research results", "Models", "Settings"]
from qts.fees import save_settings as _save_cfg, settings as _side_cfg

if "open_t" not in st.session_state:                  # ticker tabs survive a restart (saved in settings.json)
    _c0 = _side_cfg()
    st.session_state["open_t"] = [str(x) for x in (_c0.get("open_tickers") or []) if TK.resolve(str(x), {}) == x][:12]
    st.session_state["act_t"] = _c0.get("active_ticker") if _c0.get("active_ticker") in st.session_state["open_t"] \
        else (st.session_state["open_t"][0] if st.session_state["open_t"] else None)
    st.session_state["show_t"] = bool(_c0.get("show_ticker_panel", True))


def _save_tabs():
    _save_cfg(open_tickers=st.session_state["open_t"], active_ticker=st.session_state.get("act_t"),
              show_ticker_panel=st.session_state.get("show_t", True))


def _open_ticker(t: str | None):
    """Open (or switch to) a ticker tab at the top of the page; works from any callback."""
    t = (t or "").strip().upper()
    if not t:
        return
    o = [x for x in st.session_state["open_t"] if x != t]
    st.session_state["open_t"] = (o + [t])[-12:]
    st.session_state["act_t"] = t
    st.session_state["_act_prev"] = t
    st.session_state["show_t"] = True
    _save_tabs()


def _close_tab(t: str):
    """Close one ticker tab; the neighbour becomes active. Run before the tab bar is drawn (or in a callback)."""
    o = st.session_state["open_t"]
    if t not in o:
        return
    i = o.index(t)
    st.session_state["open_t"] = rest = [x for x in o if x != t]
    if st.session_state.get("act_t") == t or st.session_state.get("act_t") not in rest:
        st.session_state["act_t"] = rest[min(i, len(rest) - 1)] if rest else None
    st.session_state["_act_prev"] = st.session_state["act_t"]
    _save_tabs()


_old_t = st.query_params.get("t")                     # old ?t=XYZ links still work
if _old_t and st.session_state.get("_qp_seen") != _old_t:
    st.session_state["_qp_seen"] = _old_t
    _open_ticker(_old_t)
_goto = st.session_state.pop("_goto", None)           # set by the popup's "open as a tab"
if _goto:
    _open_ticker(_goto)


def _on_search():
    q = SB.picked(getattr(st.session_state.get("qsearch"), "go", None))
    t = TK.resolve(q, _names)
    if q and not t:
        st.session_state["_nomatch"] = q
    _open_ticker(t)


_watch = list(_side_cfg().get("watchlist") or [])
if _watch:
    def _pick_watch():
        _open_ticker(st.session_state.get("wl-pick"))
        st.session_state["wl-pick"] = None
    st.sidebar.pills("Watchlist", _watch, key="wl-pick", on_change=_pick_watch,
                     help="Click to open it as a tab at the top; add or remove with the star in a ticker's panel.")
with st.sidebar.expander("Connections"):
    from qts.config import user_env as _ue
    for _lbl, _ok, _how in (
            ("SEC contact (market intel, stock screen)", "@" in _ue("SEC_USER_AGENT"), "setx SEC_USER_AGENT"),
            ("Claude API key (AI filing summaries)", bool(_ue("ANTHROPIC_API_KEY")), "setx ANTHROPIC_API_KEY"),
            ("Alpaca key (real-time news)", bool(_ue("APCA_API_KEY_ID")), "docs/TOSS_SETUP.md"),
            ("Toss API key (real account)", bool(_ue("TOSS_CLIENT_ID")), "docs/TOSS_SETUP.md")):
        st.write(("✅ " if _ok else "⚪ ") + _lbl + ("" if _ok else f"  \n`{_how}`"))
    st.caption("Values are never shown. TradingView charts need no account.")
accs = accounts()
if not accs:
    st.warning(f"No paper accounts in {PAPER_DIR}. Start the autopilot (docs/LOCAL_AUTOPILOT.md) and come back.")
    st.stop()
from qts.gui.models import best_strategy as _best
_pref = _side_cfg().get("dashboard_account")
if _pref not in accs:
    _pref = _best(accs)
if st.session_state.get("acct-sel") not in accs:
    st.session_state["acct-sel"] = _pref
acct = st.sidebar.selectbox("Strategy account", accs, key="acct-sel",
                            on_change=lambda: _save_cfg(dashboard_account=st.session_state["acct-sel"]),
                            help=f"Remembered for next time. Default: {_best(accs)}, the best backtest Sharpe after "
                                 "the 0.25% Toss commission (reports/STRATEGY_MENU.md).")
A = PAPER_DIR / acct
state = json.loads((A / "state.json").read_text())
ledger = csv(A / "ledger.csv", parse_dates=["date"])
cands = csv(A / "candidates.csv")
trades = csv(A / "trades.csv")
nav = float(ledger["nav"].iloc[-1]) if ledger is not None and len(ledger) else 100_000.0
broker_states = sorted(STATE_DIR.glob(f"*__{acct}.json")) if STATE_DIR.exists() else []
st.sidebar.caption(f"Data folder: {ROOT}")
st.sidebar.caption(f"Last processed close: {state['meta'].get('last_processed')}")
if st.sidebar.button("Refresh"):
    st.cache_data.clear()
    st.rerun()
ks = ROOT / "KILL_SWITCH"
st.sidebar.markdown("---")
st.sidebar.markdown("**Safety**")
if ks.exists():
    st.sidebar.error("KILL SWITCH ON: no live orders will be sent")
    if st.sidebar.button("Turn kill switch OFF"):
        ks.unlink()
        st.rerun()
else:
    if st.sidebar.button("Turn kill switch ON (block all live orders)"):
        ks.write_text("set from dashboard")
        st.rerun()

_PICK_JS = """
export default function(component) {
  window.__qtsPick = component.setTriggerValue;
  if (window.__qtsPickBound2) return;                  // versioned: an open page binds the new handlers once
  window.__qtsPickBound2 = window.__qtsPickBound = true;
  document.addEventListener('keydown', function(e) {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
    var el = document.activeElement, tag = el ? el.tagName : '';
    var box = document.querySelector('.st-key-qsearch input');
    if (box && el === box) { if (!box.value) e.preventDefault(); return; }   // already there: don't type '/'
    if (tag === 'INPUT' || tag === 'TEXTAREA' || (el && el.isContentEditable)) return;
    if (!box) return;
    e.preventDefault(); box.focus(); box.click();
  }, true);
  // ticker tabs: an x on each tab (shown on hover) closes it
  var css = document.createElement('style');
  css.textContent = '.st-key-act_t button .qts-x{display:inline-flex;align-items:center;justify-content:center;' +
    'width:18px;height:18px;margin:0 -6px 0 6px;border-radius:50%;font-size:14px;line-height:1;opacity:0;' +
    'transition:opacity .12s,background .12s;cursor:pointer}' +
    '.st-key-act_t button:hover .qts-x{opacity:.7}' +
    '.st-key-act_t button .qts-x:hover{opacity:1;background:rgba(128,128,128,.35)}';
  document.head.appendChild(css);
  function decorate() {
    document.querySelectorAll('.st-key-act_t button').forEach(function(b) {
      var label = (b.innerText || '').replace('\u00d7', '').trim();
      var t = label.split(' \u00b7 ')[0].trim();
      if (!t) return;
      var x = b.querySelector('.qts-x');
      if (x && x.dataset.t === t) return;
      if (!x) { x = document.createElement('span'); x.className = 'qts-x'; x.textContent = '\u00d7'; b.appendChild(x); }
      x.dataset.t = t; x.title = 'Close ' + t;
    });
  }
  var queued = false;
  new MutationObserver(function() {
    if (queued) return; queued = true;
    requestAnimationFrame(function() { queued = false; decorate(); });
  }).observe(document.body, {childList: true, subtree: true});
  decorate();
  ['pointerdown', 'mousedown', 'mouseup', 'pointerup'].forEach(function(ev) {
    document.addEventListener(ev, function(e) {
      if (e.target && e.target.closest && e.target.closest('.qts-x')) { e.stopPropagation(); e.preventDefault(); }
    }, true);
  });
  document.addEventListener('click', function(e) {
    var x = e.target && e.target.closest ? e.target.closest('.qts-x') : null;
    if (x) {
      e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
      if (window.__qtsPick) window.__qtsPick('close', x.dataset.t + '|' + Date.now());
      return;
    }
    var a = e.target && e.target.closest ? e.target.closest('a.qts-look') : null;
    if (!a) return;
    e.preventDefault(); e.stopPropagation();
    if (window.__qtsPick) window.__qtsPick('pick', a.dataset.t + '|' + Date.now());
  }, true);
}
"""
@st.cache_resource
def _picker(js: str):                                 # js as the argument: new code, new registration
    import streamlit.components.v2 as _cv2
    return _cv2.component("qts_ticker_picker", js=js, isolate_styles=False)


with st.sidebar:
    _pick = _picker(_PICK_JS)(key="qts-picker", on_pick_change=lambda: None, on_close_change=lambda: None)
_closed = getattr(_pick, "close", None)                # the x on a ticker tab
if _closed:
    _close_tab(str(_closed).split("|")[0].strip().upper())


@st.dialog("Ticker", width="large")
def ticker_popup(t: str):
    ticker_panel(t, acct, "pop")
    if st.button("Open as a tab at the top of the page", key="pop-tab"):
        st.session_state["_goto"] = t
        st.rerun()


_picked = getattr(_pick, "pick", None)
if _picked:
    _pt = str(_picked).split("|")[0].strip().upper()
    if _pt:
        ticker_popup(_pt)

# ----------------------------------------------------------------------------- search bar + ticker tabs
@st.cache_resource
def _search_bar(js: str, css: str):
    import streamlit.components.v2 as _cv2
    return _cv2.component("qts_search", js=js, css=css, isolate_styles=False)


@st.cache_data(show_spinner=False)
def _search_data(n: int, code: float) -> dict:        # the size and the module's mtime: re-read when either changes
    return SB.payload(TK.names(), TICKER_THEME)


_search_bar(SB.JS, SB.CSS)(key="qsearch", data=_search_data(len(_names), _mtime(Path(SB.__file__))),
                           on_go_change=_on_search)
if st.session_state.get("_nomatch"):
    st.toast(f"No ticker or company matches '{st.session_state.pop('_nomatch')}'")
if st.session_state["open_t"]:
    def _on_act():
        v = st.session_state.get("act_t")
        if v is None:                                   # clicking the active tab again: keep it, toggle the panel
            st.session_state["act_t"] = st.session_state.get("_act_prev")
            st.session_state["show_t"] = not st.session_state.get("show_t", True)
        else:
            st.session_state["_act_prev"] = v
            st.session_state["show_t"] = True
        _save_tabs()

    def _close(t):
        _close_tab(t)

    def _close_all():
        st.session_state["open_t"], st.session_state["act_t"] = [], None
        _save_tabs()

    def _toggle():
        st.session_state["show_t"] = not st.session_state.get("show_t", True)
        _save_tabs()

    if st.session_state.get("act_t") not in st.session_state["open_t"]:
        st.session_state["act_t"] = st.session_state["open_t"][-1]
    st.session_state.setdefault("_act_prev", st.session_state["act_t"])
    _tb1, _tb2, _tb3, _tb4 = st.columns([7, 1, 1, 1], vertical_alignment="center", gap="small")
    _tb1.segmented_control("Open tickers", st.session_state["open_t"], key="act_t", on_change=_on_act,
                           label_visibility="collapsed",
                           format_func=lambda x: f"{x} · {_names.get(x, '')[:18]}" if _names.get(x) else x)
    _a = st.session_state["act_t"]
    _shown = st.session_state.get("show_t", True)
    _tb2.button("Hide" if _shown else "Show", key="tk-toggle", on_click=_toggle, width="stretch",
                icon=":material/expand_less:" if _shown else ":material/expand_more:",
                help="Collapse or expand the chart panel (clicking the selected ticker does the same)")
    _tb3.button("Close", key="tk-close", on_click=_close, args=(_a,), width="stretch", icon=":material/close:",
                help=f"Close the {_a} tab")
    _tb4.button("All", key="tk-closeall", on_click=_close_all, width="stretch", icon=":material/clear_all:",
                help="Close all ticker tabs")
    if st.session_state.get("show_t", True) and _a:
        with st.container(border=True):
            ticker_panel(_a, acct, "top")

# A tab's content is empty until the rerun sends it. Without a minimum height the page gets shorter for that moment (or
# for good, on a short tab) and the browser moves the scroll position up. One screen is enough to keep the tab bar still.
st.html("<style>.st-key-tab { min-height: 100vh; }</style>")
_def_tab = _side_cfg().get("start_tab") or "My real account"
(tab_real, tab_cand, tab_heat, tab_breadth, tab_macro, tab_lab, tab_letf, tab_intel, tab_look, tab_over, tab_hold,
 tab_orders, tab_all, tab_fwd, tab_res, tab_models, tab_set) = st.tabs(TABS, key="tab", bind="query-params",
                                                  default=_def_tab if _def_tab in TABS else "My real account")

# ----------------------------------------------------------------------------- heatmaps
with tab_heat:
    if tab_heat.open:
        from qts.gui import heatmap as HM
        hm_src = st.radio("Heatmap", ["Market (live, TradingView)", "Model list by theme", "All US stocks by sector"],
                          horizontal=True, key="hm-src")
        if hm_src.startswith("Market"):
            h1, h2 = st.columns(2)
            src_ = h1.selectbox("Stocks", list(HM.SOURCES), key="hm-tv-src")
            per_ = h2.selectbox("Color by change over", list(HM.PERIODS), key="hm-tv-per")
            components.html(HM.tv_heatmap(HM.SOURCES[src_], HM.PERIODS[per_], ui_theme(), 680), height=690)
            st.caption("Live from TradingView: blocks sized by market cap, grouped by sector, colored by price change. "
                       "Click a block for the stock; use the search box for this dashboard's ranks.")
        elif hm_src.startswith("Model"):
            FR, fsrc = TI.full_model_ranking(acct)
            if FR is None:
                st.info(fsrc)
            else:
                h1, h2 = st.columns(2)
                col_ = h1.selectbox("Color", ["E[20d vs avg] (mu)", "P(top 20%)", "P(bottom 20%)", "price change 1d",
                                              "price change 20d"], key="hm-m-col")
                size_ = h2.selectbox("Size", ["equal", "would hold (weight)"], key="hm-m-size")
                D = FR.copy()
                D["group"] = D["theme"].replace("", "other")
                if "change" in col_:
                    n_ = 1 if "1d" in col_ else 20
                    px_ = last_prices_n(tuple(D["ticker"]), n_)
                    D["value"] = D["ticker"].map(px_)
                    fmt_, dom_ = "+.1%", (-0.1, 0.1) if n_ == 20 else (-0.03, 0.03)
                else:
                    c_ = {"E": "mu", "P(top": "p_top", "P(bot": "p_bottom"}[col_[:6] if col_.startswith("P(") else "E"]
                    D["value"] = D[c_]
                    fmt_ = "+.1%" if c_ == "mu" else ".0%"
                    _m = float(D[c_].abs().quantile(0.9) or 0.01)
                dom_ = (-_m, _m) if c_ == "mu" else (0.0, max(0.3, float(D[c_].quantile(0.95))))
                D["size"] = 1.0 if size_ == "equal" else D["weight"].fillna(0) + 0.002
                T = HM.treemap(D, "group", "size")
                import altair as alt
                st.altair_chart(HM.chart(T, "value", fmt=fmt_, domain=dom_, scheme="redyellowgreen" if
                                         "bottom" not in col_ else "yelloworangered", tooltip=[
                    "ticker", "group", "rank", alt.Tooltip("value:Q", format=fmt_), alt.Tooltip("weight:Q", format=".1%"),
                    "why"]), width="stretch")
                st.caption(f"{acct}: its {len(D)} stocks grouped by theme ({fsrc}). Hover a block for the rank and the "
                           "reasons; search the ticker for the full panel.")
        else:
            S_h = screen_now()
            if S_h is None:
                st.info("No all-US screen yet (Ticker lookup & rankings tab).")
            else:
                h1, h2, h3 = st.columns(3)
                col_ = h1.selectbox("Color", ["cheapness (value pct)", "quality pct", "12-1m momentum",
                                              "warning signs"], key="hm-s-col")
                top_ = h2.slider("Largest N stocks", 100, len(S_h), min(600, len(S_h)), 50, key="hm-s-n")
                secs_ = h3.multiselect("Sectors", sorted(x for x in S_h["sector"].unique() if x), key="hm-s-sec")
                D = S_h.copy()
                if secs_:
                    D = D[D["sector"].isin(secs_)]
                D = D.nlargest(top_, "mcap")
                c_ = {"che": "value_pct", "qua": "quality_pct", "12-": "mom", "war": "trap"}[col_[:3]]
                D["value"], D["group"], D["size"] = D[c_], D["sector"].replace("", "other"), D["mcap"]
                fmt_ = {"value_pct": ".0%", "quality_pct": ".0%", "mom": "+.0%", "trap": ".0f"}[c_]
                dom_ = {"value_pct": (0, 1), "quality_pct": (0, 1), "mom": (-0.5, 0.5), "trap": (0, 4)}[c_]
                T = HM.treemap(D, "group", "size")
                import altair as alt
                st.altair_chart(HM.chart(T, "value", fmt=fmt_, domain=dom_, scheme="redyellowgreen" if c_ != "trap"
                                         else "yelloworangered", tooltip=[
                    "ticker", "company", "group", "verdict", alt.Tooltip("value:Q", format=fmt_),
                    alt.Tooltip("mcap:Q", format=",.3s"), "reasons"]), width="stretch")
                st.caption(f"All-US value screen ({S_h['month'].iloc[0]}), the largest {len(D)} stocks sized by market "
                           "cap and grouped by sector. Green = cheaper / higher quality / stronger momentum; for warning "
                           "signs red = more.")

# ----------------------------------------------------------------------------- leveraged ETF screener
with tab_letf:
    if tab_letf.open:
        lp = ROOT / "letf_screen" / "latest.csv"
        st.caption("All 2x / 3x / inverse ETFs in the catalog (68), ranked from their index's trend and the macro "
                   "regime, with bear / base / bull targets and how long the trend typically lasts. Method and "
                   "walk-forward test: reports/LETF_SCREENER.md. Refreshed hourly in the US session by the autopilot.")
        if st.button("Update now (first run takes a few minutes)", key="letf-run"):
            with st.spinner("screening..."):
                import subprocess, sys as _sys
                r_ = subprocess.run([_sys.executable, "-m", "qts", "letf"], capture_output=True, text=True)
                if r_.returncode != 0:
                    st.code((r_.stdout + r_.stderr)[-1500:])
                st.rerun()
        if lp.exists():
            Lf = pd.read_csv(lp)
            st.write(f"Updated {pd.Timestamp(lp.stat().st_mtime, unit='s'):%Y-%m-%d %H:%M} "
                     f"| macro regime: **{Lf['regime'].iloc[0]}**")
            a1, a2, a3, a4 = st.columns(4)
            only_sl = a1.checkbox("Shortlist only", key="letf-sl")
            lev = a2.multiselect("Leverage", sorted(Lf["leverage"].unique()), key="letf-lev")
            cls = a3.multiselect("Asset class", sorted(Lf["asset_class"].unique()), key="letf-cls")
            hide_inv = a4.checkbox("Hide inverse", key="letf-inv")
            V = Lf.copy()
            if only_sl:
                V = V[V["shortlist"]]
            if lev:
                V = V[V["leverage"].isin(lev)]
            if cls:
                V = V[V["asset_class"].isin(cls)]
            if hide_inv:
                V = V[V["leverage"] > 0]
            cols = ["rank", "shortlist", "ticker", "leverage", "wrapper", "name", "price", "trend", "trend_age_days",
                    "index_vs_200d", "exp_1m", "p_up_1m", "target_bear", "target_base", "target_bull", "days_base",
                    "days_bull", "trend_alive_1m", "trend_alive_3m", "trend_flip_price", "note"]
            table(V[[c for c in cols if c in V]], {
                "price": "{:,.2f}", "index_vs_200d": "{:+.1%}", "exp_1m": "{:+.1%}", "p_up_1m": "{:.0%}",
                "target_bear": "{:,.2f}", "target_base": "{:,.2f}", "target_bull": "{:,.2f}", "trend_alive_1m": "{:.0%}",
                "trend_alive_3m": "{:.0%}", "trend_flip_price": "{:,.2f}"}, height=650)
            st.caption("bull / base: the price if the index makes a strong (75th percentile) / typical (median) further "
                       "move in its trend direction before the trend ends, reached in about days_bull / days_base "
                       "trading days (these are PEAKS of past trends, i.e. optimistic). bear: the price if the trend "
                       "breaks (index back at its 200-day average) = trend_flip_price; for products against the trend the "
                       "cases are reversed. exp_1m / p_up_1m: average outcome and chance of a gain over the next month in "
                       "similar past situations, after volatility decay. trend_alive: share of similar trends still alive "
                       "after 1 / 3 months.")
        else:
            st.info("No screen yet: click Update now, or run `python -m qts letf`.")

# ----------------------------------------------------------------------------- breadth, macro, signal lab
from types import SimpleNamespace as _NS
_H = _NS(table=table, go=_go, theme=ui_theme)
with tab_breadth:
    if tab_breadth.open:
        from qts.gui import panels_market as PM
        PM.breadth_tab(_H)
with tab_macro:
    if tab_macro.open:
        from qts.gui import panels_market as PM
        PM.macro_tab(_H)
with tab_lab:
    if tab_lab.open:
        from qts.gui import panels_market as PM
        PM.signal_lab_tab(_H)

# ----------------------------------------------------------------------------- market intel
with tab_intel:
    if tab_intel.open:
        ip = ROOT / "intel" / "latest.json"
        if not ip.exists():
            st.info("No report yet. Turn it on below (the autopilot then runs it every hour) or click Run now. "
                    "Needs SEC_USER_AGENT (docs/INTEL.md).")
        c1, c2, c3 = st.columns([2, 2, 1])
        from qts.fees import save_settings as _sv, settings as _st
        _c = _st()
        on = c1.toggle("Hourly report with the autopilot", bool(_c.get("intel_enabled")), key="intel-on")
        use_ai = c2.toggle("AI summaries of important filings (Claude API key needed)", bool(_c.get("intel_ai", True)),
                           key="intel-ai")
        if c3.button("Save", key="intel-save"):
            _sv(intel_enabled=on, intel_ai=use_ai)
            st.success("saved")
        if st.button("Run now (first run can take several minutes)", key="intel-run"):
            with st.spinner("reading SEC filings..."):
                try:
                    from qts.intel.report import build as _ib
                    _ib(hours=1.0)
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
        if ip.exists():
            R = json.loads(ip.read_text())
            st.caption(f"Report of {R['generated'][:16].replace('T', ' ')} UTC | AI summaries: "
                       f"{R['ai_used'] if R['ai_enabled'] else 'off'}")
            m = R.get("market") or {}
            if m and "error" not in m:
                cols = st.columns(len(m))
                for col, (k, v) in zip(cols, m.items()):
                    col.metric(k, f"{v['last']:,.2f}", f"{v['day']:+.1%}")
            F = pd.DataFrame(R.get("filings", []))
            if len(F):
                f1, f2, f3, f4 = st.columns(4)
                secs = f1.multiselect("Sector", sorted(F["sector"].unique()), key="intel-sec")
                stat = f2.multiselect("Status", ["healthy", "watch", "speculative", "likely failing / high risk"],
                                      key="intel-stat")
                only_mine = f3.checkbox("Only my holdings / candidates", key="intel-mine")
                min_mat = f4.slider("Min. importance", 0, 3, 0, key="intel-mat")
                G = F.copy()
                if secs:
                    G = G[G["sector"].isin(secs)]
                if stat:
                    G = G[G["status"].isin(stat)]
                if only_mine:
                    G = G[G["mine"]]
                G = G[G["materiality"] >= min_mat]
                G["class"] = G["tags"].map(lambda x: ", ".join(x))
                G["mcap $B"] = G["mcap"].map(lambda x: x / 1e9 if x else None)
                G["red flags"] = G["flags"].map(lambda x: "; ".join(x))
                G["AI summary"] = G.get("ai", pd.Series(index=G.index, dtype=object)).map(
                    lambda a: f"[{a['sentiment']}] {a['summary']}" if isinstance(a, dict) else "")
                st.write(f"{len(G)} of {len(F)} new filings")
                table(G.sort_values(["materiality", "risk_score"], ascending=False)[
                    ["ticker", "company", "sector", "class", "mcap $B", "risk_score", "status", "form", "meaning", "tone",
                     "red flags", "AI summary", "url"]], {"mcap $B": "{:,.1f}"}, height=600)
            news = {k: v for k, v in (R.get("news") or {}).items() if not k.startswith("_")}
            if news:
                st.markdown("**News on your holdings and candidates**")
                table(pd.DataFrame([dict(ticker=k, score=v["score"], articles=v["n"], headline=v.get("headline"))
                                    for k, v in news.items()]).sort_values("score"), {"score": "{:+.2f}"}, height=360)
            reps = sorted((ROOT / "intel").glob("*/*.md"))[-48:]
            if reps:
                pick = st.selectbox("Past reports", [str(p.relative_to(ROOT / "intel")) for p in reversed(reps)],
                                    key="intel-past")
                with st.expander("Open report"):
                    st.markdown((ROOT / "intel" / pick).read_text())

# ----------------------------------------------------------------------------- lookup / what-if
with tab_look:
    if tab_look.open:
        from qts.paper.lookup import lookup, ranking, what_if
        st.caption(f"Strategy: **{acct}** (change it in the sidebar). The model ranks stocks against each other for the "
                   "next 20 trading days and rebalances weekly; its 20-day price targets come from that expected "
                   "return (price x (1 + expected 20-day return)).")
        st.subheader("Look up a ticker")
        st.caption("Opens the ticker as a tab at the top of the page, like the search bar (which also finds "
                   "companies by name; press / to jump to it).")
        tk = st.text_input("Ticker", "", key="look-t", placeholder="e.g. NVDA",
                           on_change=lambda: _open_ticker(TK.resolve(st.session_state.get("look-t"), _names))).strip().upper()
        if tk:
            r = lookup(tk, acct)
            if r["found"]:
                c1, c2, c3, c4 = st.columns(4)
                c1.metric(f"Rank in {acct}", f"{r['rank']} / {r['of']}")
                c2.metric("P(top 20%)", f"{r['p_top']:.0%}", f"P(bottom 20%) {r['p_bottom']:.0%}", delta_color="off")
                c3.metric("Expected 20-day vs average stock", f"{r['mu']:+.2%}")
                if r["low"] is not None:
                    c4.metric("Likely range (~80%)", f"{r['low']:+.1%} .. {r['high']:+.1%}")
                st.write(f"**{r['verdict']}** - {r['lean']}. Theme: {r['theme'] or '-'}. Bad-case loss (CVaR 20%): "
                         f"{r['cvar']:.1%}." + (f" 20-day target ${r['target_20d']:,.2f} from ${r['price']:,.2f} "
                                                 f"(good case ${r['good_case_20d']:,.2f}, bad case "
                                                 f"${r['bad_case_20d']:,.2f})." if r.get("target_20d") else ""))
                extra = []
                if "flow" in r:
                    extra.append(f"sector flow {float(r['flow']):+.2f}")
                if "news" in r:
                    extra.append(f"news {float(r['news']):+.2f} from {int(r.get('news_n', 0))} articles"
                                 + (f" - \"{r['news_headline']}\"" if r.get("news_headline") else ""))
                if extra:
                    st.write("; ".join(extra))
                st.caption(f"Source: {r['source']}. 'vs average stock' means relative to the other stocks in the list, "
                           "not an absolute price forecast.")
            st.caption(f"{tk}'s chart and every model's rank are open at the top of the page.")

        st.subheader("Full rankings")
        S_all = screen_now()
        src_opts = [f"Model ranking: {acct} (all of its stocks)"] + (
            [f"All US stocks: value screen ({len(S_all):,} stocks)"] if S_all is not None else [])
        rsrc = st.radio("Ranking", src_opts, key="rank-src", horizontal=True)
        if rsrc.startswith("Model"):
            FR, fsrc = TI.full_model_ranking(acct)
            if FR is None:
                st.info(fsrc)
            else:
                st.caption(f"{len(FR)} stocks, {fsrc}. The model only scores the 100 stocks in qts/universe.py; for "
                           "other stocks use the all-US screen. " + TI.SCORE_NOTE +
                           " why = model inputs that stand out for that stock, not the reason for its rank.")
                table(FR, {"score": "{:+.4f}", "upside/downside": "{:.2f}", "weight": "{:.1%}",
                           "p_top": "{:.0%}", "p_bottom": "{:.0%}", "mu": "{:+.2%}",
                           "cvar": "{:.1%}", "price": "{:,.2f}", "target_20d": "{:,.2f}"}, height=640)
        else:
            st.caption(f"Data {S_all['month'].iloc[0]} month end. Every US-listed non-financial stock with price >= $5 and "
                       "market cap >= $300M, ranked by cheapness (1 = cheapest: mean percentile of EBIT/EV, FCF yield, "
                       "earnings yield, book/market). warning signs = how many of 8 value-trap signs are on "
                       "(0-1 clean, 3+ risky). In the 2012-2026 study cheap stocks did NOT beat SPY, but the warning "
                       "signs flagged 5-18x more blow-ups (reports/value/VALUE_STOCKS.md). A screen, not advice.")
            f1, f2, f3, f4 = st.columns(4)
            secs = f1.multiselect("Sector", sorted(x for x in S_all["sector"].unique() if x), key="scr-sec")
            vd = f2.multiselect("Verdict", ["cheap, clean", "cheap, 2 warning signs", "middle", "expensive"],
                                key="scr-vd", help="value-trap risk rows match any verdict filter below")
            mx = f3.slider("Max warning signs", 0, 8, 8, key="scr-mx")
            mc = f4.number_input("Min market cap ($B)", 0.0, 5000.0, 0.0, 1.0, key="scr-mc")
            V = S_all
            if secs:
                V = V[V["sector"].isin(secs)]
            if vd:
                V = V[V["verdict"].map(lambda s: any(s.startswith(x) for x in vd))]
            V = V[(V["trap"] <= mx) & (V["mcap"] >= mc * 1e9)]
            st.write(f"{len(V):,} of {len(S_all):,} stocks (rank stays the rank among all {len(S_all):,})")
            table(screen_view(V), SCREEN_FMT, height=700)
            from qts.research import stock_screen as SS
            lock = (SS.SD.DATA / "screen.lock").exists()
            if st.button("Refresh with new prices and SEC data (about an hour, runs in the background)",
                         key="scr-refresh", disabled=lock):
                p_ = SS.start_background(prices=True, sec=True)
                st.success("started; the table updates when it finishes" if p_ else "a refresh is already running")
            if lock:
                st.caption(f"A refresh is running (log: {SS.SD.DATA / 'screen_refresh.log'}).")
            st.caption("The autopilot refreshes this screen once a month by itself.")
        st.subheader("What if the account had more (or less) money?")
        st.caption("The model's weights don't depend on account size, so more money means the same stocks in the same "
                   "proportions, just more shares (and less rounding).")
        cap = st.number_input("Account size (USD)", 100.0, 1e8, 50_000.0, 1000.0, key="wi-cap")
        frac = st.checkbox("Fractional shares (Toss: regular session only)", True, key="wi-frac")
        snap_rows = (st.session_state.get("real-snap") or {}).get("rows") or []
        cmp_real = st.checkbox("Compare with my real holdings (load 'My real account' first)", False, key="wi-cmp",
                               disabled=not snap_rows)
        if st.button("Calculate", key="wi-go"):
            try:
                df_r, _ = ranking(acct)
                names = tuple(sorted(set(df_r.index[df_r["weight"].fillna(0) > 0]) |
                                     {x["symbol"] for x in snap_rows})) if df_r is not None else ()
                px = last_prices(names).to_dict() if names else {}
                held = {x["symbol"]: x["quantity"] for x in snap_rows} if cmp_real else None
                tbl, meta = what_if(cap, acct, px, fractional=frac, held=held)
                st.write(f"{meta['names']} stocks, ${meta['invested']:,.0f} invested, ${meta['cash']:,.0f} cash "
                         f"(from the {meta['source']}).")
                st.dataframe(tbl.style.format({"weight": "{:.1%}", "price": "{:,.2f}", "shares": "{:.4g}",
                                               "value": "${:,.0f}", "now": "{:.4g}", "trade": "{:+.4g}"}, na_rep="-"),
                             width="stretch", hide_index=True)
            except Exception as e:
                st.error(str(e))

# ----------------------------------------------------------------------------- real account
with tab_real:
    if tab_real.open:
        import os
        st.caption("Read-only view of your actual brokerage account (US stocks). The other tabs show the paper "
                   "simulation that started with $100,000; it is separate from your real money.")
        bname = st.selectbox("Broker", ["toss", "alpaca"], index=0, key="real-broker")
        creds = (os.environ.get("TOSS_CLIENT_ID") and os.environ.get("TOSS_CLIENT_SECRET")) if bname == "toss" \
            else os.environ.get("ALPACA_API_KEY_ID")
        if not creds:
            st.info("No API key found in this window's environment. Set TOSS_CLIENT_ID / TOSS_CLIENT_SECRET "
                    "(docs/TOSS_SETUP.md, Step 2), then restart the dashboard.")
        elif st.button("Load / refresh from broker", key="real-load") or st.session_state.get("real-snap"):
            try:
                if st.session_state.get("real-snap") is None or st.session_state.get("real-load"):
                    from qts.brokers.live import snapshot
                    from qts.brokers.live import armed_strategies
                    arm_now = armed_strategies(bname)
                    st.session_state["real-snap"] = snapshot(bname, arm_now[0][0] if arm_now else acct)
                snap = st.session_state["real-snap"]
                rows = pd.DataFrame(snap["rows"])
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("US account value", f"${snap['nav']:,.2f}")
                c2.metric("USD cash (buying power)", f"${snap['cash']:,.2f}")
                if len(rows) and "pnl_after_fees" in rows and rows["pnl_after_fees"].notna().any():
                    c3.metric("Unrealised P&L after fees & tax", f"${rows['pnl_after_fees'].sum():,.2f}",
                              f"before costs ${rows['pnl'].sum():,.2f}", delta_color="off")
                elif len(rows) and rows["pnl"].notna().any():
                    c3.metric("Unrealised P&L (before fees)", f"${rows['pnl'].sum():,.2f}")
                c4.metric("Mode", f"{snap['mode']}{' (ARMED)' if snap['armed'] else ' (not armed)'}")
                cfg = snap["armed_cfg"] or {}
                st.write(f"**Trading window now:** {snap['session'] or 'closed'} ({snap['session_why']})")
                if cfg:
                    gd = cfg.get("guard_drop") or 0
                    gtxt = f"{gd:.0%} drop -> keep {cfg.get('guard_keep', 0.5):.0%}" if gd else "off"
                    st.caption(f"sessions: {cfg.get('sessions', 'regular')} | gap guard: {gtxt} | reserve "
                               f"{cfg.get('reserve_pct', 0.02):.0%} | excluded: {', '.join(cfg.get('exclude') or []) or 'none'}")
                if snap["guard"].get("active"):
                    st.error(f"Gap guard fired on {snap['guard'].get('date')} (drop {snap['guard'].get('drop', 0):.1%}); "
                             "no re-buying until the next weekly decision.")
                st.caption(f"Targets from: {snap['target_source']} | loaded {snap['time'][:19]} | fees & taxes paid on "
                           f"system orders so far: ${snap.get('fees_paid', 0):,.2f}")
                if len(rows):
                    show = rows[["symbol", "name", "quantity", "avg_price", "last_price", "value", "pnl", "pnl_pct"] +
                                [c for c in ("pnl_after_fees", "pnl_after_fees_pct") if c in rows] +
                                ["weight", "target_weight", "plan"]]
                    table(show, {"quantity": "{:.6g}", "avg_price": "{:,.2f}", "last_price": "{:,.2f}",
                                 "value": "${:,.2f}", "pnl": "${:,.2f}", "pnl_pct": "{:+.1%}",
                                 "pnl_after_fees": "${:,.2f}", "pnl_after_fees_pct": "{:+.1%}",
                                 "weight": "{:.1%}", "target_weight": "{:.1%}"}, height=420, filter_box=False)
                    st.caption("plan = what the next run would do (approximate; `qts broker plan` shows the exact orders).")
            except Exception as e:
                st.error(f"Could not read the account: {e}")


        # ------------------------------------------------------------------ controls
        st.markdown("---")
        st.subheader("Controls")
        from qts.brokers import live as L
        from qts.strategies import registry as R
        from qts.letf import LETF_LEVERAGE as _LEV

        def _uses_letf(n):                      # any strategy that may buy 2x/3x ETFs needs the leveraged policy
            try:
                from dataclasses import asdict
                p = R.get(n).params
                d = asdict(p) if p is not None and hasattr(p, "__dataclass_fields__") else {}
                return (d.get("bull_gross", 1.0) > 1.0 or d.get("sleeve_weight", 0) > 0 or "meta_kelly" in n
                        or n.startswith(("macro_", "v8_mix")) or "220" in n
                        or any(k in n for k in ("lev", "_130", "_220", "_300")))
            except Exception:
                return False
        CHOICES = sorted([n for n in R.names() if n.startswith(("v5_", "v6_", "v7_", "v8_", "macro_"))],
                         key=lambda n: (not n.startswith(("v8_", "v7_", "macro_")), n))
        LEVERAGED = {n for n in CHOICES if _uses_letf(n)}
        armed_list = L.armed_strategies(bname)
        snap = st.session_state.get("real-snap") or {}
        held_syms = sorted(r["symbol"] for r in snap.get("rows", []) if r.get("quantity", 0) > 0)
        if armed_list:
            a_name, a_cfg = armed_list[0]
            st.success(f"ARMED: **{a_name}** on {bname} | mode {a_cfg.get('mode')} | until {a_cfg.get('until')} | "
                       f"sessions {a_cfg.get('sessions', 'regular')} | policy {a_cfg.get('policy')}")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Hold list** (never bought or sold by the system)")
                cur = list(a_cfg.get("exclude") or [])
                opts = sorted(set(held_syms) | set(cur))
                pick = st.multiselect("Hold these", opts, default=cur, key="hold-pick",
                                      help="Load the account above to pick from your holdings.")
                extra = st.text_input("Other tickers (comma-separated)", "", key="hold-extra")
                new = sorted(set(pick) | {t.strip().upper() for t in extra.split(",") if t.strip()})
                removed = sorted(set(cur) - set(new))
                if removed:
                    st.warning(f"Removing {', '.join(removed)} from the hold list lets the system SELL them if the "
                               "strategy doesn't want them.")
                ok_rm = st.checkbox("I understand", key="hold-ok") if removed else True
                if st.button("Save hold list", key="hold-save", disabled=not ok_rm):
                    L.set_exclude(bname, a_name, new)
                    st.session_state["real-snap"] = None
                    st.success(f"hold list: {', '.join(new) or 'none'}")
                    st.rerun()
            with c2:
                st.markdown("**Stop trading**")
                st.caption("Disarm: no more orders; your positions stay as they are.")
                if st.button(f"Disarm {a_name}", key="disarm-real", type="primary"):
                    L.disarm(bname, a_name)
                    st.session_state["real-snap"] = None
                    st.rerun()
        else:
            st.warning(f"Nothing is armed on {bname}: no orders will be sent.")

        with st.expander("Live risk (tick-level monitor)", expanded=True):
            from qts.fees import save_settings as _save, settings as _cfg
            c0 = _cfg()
            cc1, cc2, cc3 = st.columns([2, 2, 1])
            mon = cc1.toggle("Run the real-time risk monitor (with the autopilot)", bool(c0.get("intraday_monitor")),
                             key="mon-on")
            brk = cc2.number_input("Catastrophe breaker: sell a holding that falls this % below yesterday's close "
                                   "(0 = off)", 0.0, 60.0, float(c0.get("breaker_pct", 0.0)) * 100, 5.0, key="mon-brk")
            if cc3.button("Save", key="mon-save"):
                _save(intraday_monitor=mon, breaker_pct=brk / 100)
                st.success("saved")
            sp = ROOT / "logs" / "intraday_state.json"
            if not sp.exists():
                st.caption("No live data yet: turn the monitor on (the autopilot starts it) or run "
                           "`python -m qts broker intraday`.")
            else:
                S = json.loads(sp.read_text())
                if S.get("error"):
                    st.error(f"monitor error: {S['error']}")
                else:
                    st.caption(f"Updated {S['time'][11:19]} UTC | strategy {S.get('strategy')} | macro regime "
                               f"{S.get('regime') or '-'}")
                    t = S.get("totals", {})
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Positions value", f"${t.get('value', 0):,.0f}")
                    m2.metric("P&L today", f"${t.get('pnl_today', 0):,.0f}")
                    m3.metric("1-day 95% VaR", f"${t.get('var95_1d', 0):,.0f}",
                              help="Loss not exceeded on 95% of days, at the current (live or 20-day) volatility")
                    fp = S.get("flip_prob")
                    m4.metric("Trend-signal flip at today's close", f"{fp:.0%}" if fp == fp and fp is not None else "-",
                              help=S.get("flip_note"))
                    if S.get("qqq") and S.get("qqq_ma200"):
                        st.write(f"QQQ {S['qqq']:,.2f} vs 200-day level {S['qqq_ma200']:,.2f} "
                                 f"({S['qqq'] / S['qqq_ma200'] - 1:+.1%}); {S.get('flip_note')}")
                    rows = pd.DataFrame(S.get("positions", []))
                    if len(rows):
                        cols = ["symbol", "qty", "last", "value", "pnl_today", "pnl_today_pct", "pnl_vs_avg_pct",
                                "sigma_live", "sigma_20d", "exp_1d", "var95_1d", "es95_1d", "reward_risk"]
                        table(rows[[c for c in cols if c in rows]], {
                            "last": "{:,.2f}", "value": "${:,.0f}", "pnl_today": "${:,.0f}", "pnl_today_pct": "{:+.1%}",
                            "pnl_vs_avg_pct": "{:+.1%}", "sigma_live": "{:.0%}", "sigma_20d": "{:.0%}",
                            "exp_1d": "${:,.2f}", "var95_1d": "${:,.0f}", "es95_1d": "${:,.0f}",
                            "reward_risk": "{:+.3f}"}, height=420, filter_box=False)
                    if S.get("breaker"):
                        st.error(f"Catastrophe breaker: {S['breaker']}")
                    st.caption("Expected returns are historical averages for the model's current state, not forecasts "
                               "of today. Your average price does not change the forward outlook; it only matters "
                               "for tax.")
                if st.button("Refresh", key="mon-refresh"):
                    st.rerun()

        with st.expander("News & fee settings"):
            from qts.fees import save_settings, settings as _settings
            cs = _settings()
            nw = st.slider("News weight (0 = ignore news, 1 = default, 3 = strong)", 0.0, 3.0,
                           float(cs["news_weight"]), 0.25, key="set-nw",
                           help="Scales how much news moves the expected return in rankings, and how much the news "
                                "watch sells (50% x weight) or buys (3% x weight, max 6%).")
            nwatch = st.toggle("News watch: react to fresh news between weekly decisions", bool(cs["news_watch"]),
                               key="set-watch", help="Checks holdings and top candidates every 15 minutes while the "
                                                     "autopilot runs; trades only in allowed sessions and only when "
                                                     "the news moves the expected return by more than the fees.")
            has_apca = bool(os.environ.get("APCA_API_KEY_ID") and os.environ.get("APCA_API_SECRET_KEY"))
            nstream = st.toggle("Real-time news stream (Alpaca / Benzinga, seconds)", bool(cs.get("news_stream", True)),
                                key="set-stream", disabled=not has_apca,
                                help="Needs a free Alpaca account key (APCA_API_KEY_ID / APCA_API_SECRET_KEY). Without "
                                     "it, the news watch checks every 15 minutes.")
            if not has_apca:
                st.caption("Real-time stream: no Alpaca key found in this window's environment (docs/TOSS_SETUP.md).")
            comm = st.number_input("Commission per trade (%)", 0.0, 1.0, float(cs["commission_rate"]) * 100, 0.01,
                                   key="set-comm", help="`qts broker status` reads your actual Toss rate and fills it in.")
            if st.button("Save settings", key="set-save"):
                save_settings(news_weight=nw, news_watch=nwatch, news_stream=nstream, commission_rate=comm / 100)
                st.success("saved (the autopilot picks it up within a minute)")
            sp, lp = ROOT / "logs" / "newsstream_status.json", ROOT / "logs" / "newsstream.jsonl"
            if sp.exists():
                ss = json.loads(sp.read_text())
                st.write(f"**Stream:** {ss.get('state')} " + " | ".join(f"{k} {v}" for k, v in ss.items() if k != "state"))
            if lp.exists():
                recent = [json.loads(x) for x in lp.read_text().splitlines()[-300:] if x.strip()]
                lags = pd.Series([r["lag_s"] for r in recent if r.get("lag_s") is not None])
                if len(lags):
                    st.caption(f"Headline delay (publication -> your PC), last {len(lags)}: median {lags.median():.1f}s, "
                               f"90% within {lags.quantile(0.9):.1f}s")
                rel = [r for r in recent if r.get("relevant")][-15:]
                if rel:
                    st.dataframe(pd.DataFrame(rel)[["at", "lag_s", "relevant", "title"]].iloc[::-1],
                                 width="stretch", hide_index=True)

        with st.expander("Arm / switch strategy" if armed_list else "Arm a strategy", expanded=not armed_list):
            import contextlib
            import io
            from datetime import date, timedelta
            _armed_now = armed_list[0][0] if armed_list else None
            strat = st.selectbox("Strategy", CHOICES, key="arm-strat",
                                 index=CHOICES.index(_armed_now) if _armed_now in CHOICES else 0,
                                 format_func=lambda n: n + ("  (leveraged ETFs)" if n in LEVERAGED else ""))
            try:
                st.caption(R.get(strat).description)
            except Exception:
                pass
            pol = "kr_retail_leveraged_index" if strat in LEVERAGED else "kr_retail_basic"
            has_acct = (PAPER_DIR / strat / "state.json").exists()
            has_prev = (ROOT / "previews" / strat / "latest.csv").exists()
            if not (has_acct or has_prev):
                st.warning(f"{strat} has no model run on this PC yet, so after arming there is nothing to trade until "
                           f"its first daily update. To start it now (takes several minutes), run:\n\n"
                           f"`.venv\\Scripts\\python -m qts paper run --strategy {strat}`\n\n"
                           f"then `.venv\\Scripts\\python -m qts preview --strategy {strat}`")
            if strat in LEVERAGED:
                st.info("Buys 2x/3x index ETFs: Korean rules require the leveraged-ETF course and deposit on your account "
                        "first. Policy: kr_retail_leveraged_index.")
            c1, c2, c3 = st.columns(3)
            mode = c1.selectbox("Scope", ["full", "sub"], key="arm-mode",
                                format_func=lambda m: "whole US account" if m == "full" else "budget only")
            budget = c1.number_input("Budget USD (budget only)", 0.0, value=1000.0, step=100.0, key="arm-budget") \
                if mode == "sub" else None
            until = c1.date_input("Trade until", date.today() + timedelta(days=180), key="arm-until")
            sessions = c2.selectbox("Trading hours", ["regular", "extended"], key="arm-sess",
                                    format_func=lambda x: "regular session only" if x == "regular"
                                    else "also day / pre / after market")
            reserve = c2.number_input("Cash reserve %", 0.0, 50.0, 2.0, 0.5, key="arm-res")
            slip = c2.number_input("Max slippage %", 0.2, 5.0, 1.5, 0.1, key="arm-slip")
            gd = c3.number_input("Gap guard: drop % (0 = off)", 0.0, 50.0, 0.0, 1.0, key="arm-gd")
            gk = c3.number_input("Gap guard: keep %", 0.0, 100.0, 50.0, 5.0, key="arm-gk")
            cur_ex = list((armed_list[0][1].get("exclude") or [])) if armed_list else []
            hold = st.multiselect("Hold list", sorted(set(held_syms) | set(cur_ex)), default=cur_ex, key="arm-hold")
            phrase = f"{strat} FULL" if mode == "full" else f"{strat} {int(budget or 0)}"
            if armed_list and armed_list[0][0] != strat:
                st.warning(f"This disarms {armed_list[0][0]} and hands the account to {strat}. At the next run it "
                           "rebalances to the new strategy's targets (sells what it doesn't want).")
            typed = st.text_input(f"Type  {phrase}  to confirm (real orders)", key="arm-typed")
            if st.button("Arm", key="arm-go", disabled=typed.strip() != phrase):
                buf = io.StringIO()
                try:
                    with contextlib.redirect_stdout(buf):
                        L.arm(bname, strat, budget, pol, str(until), confirm=lambda _: typed.strip(), mode=mode,
                              reserve_pct=reserve / 100, exclude=hold, max_slippage=slip / 100, sessions=sessions,
                              guard_drop=gd / 100, guard_keep=gk / 100, replace_other=True)
                    st.success("Armed. The autopilot (started with broker toss) follows the armed strategy from its "
                               "next step; no restart needed.")
                    st.session_state["real-snap"] = None
                except SystemExit as e:
                    st.error(str(e))
                except Exception as e:
                    st.error(f"arm failed: {e}")
                st.code(buf.getvalue() or "", language=None)


# ----------------------------------------------------------------------------- overview
with tab_over:
    if tab_over.open:
        eng = state["engine"]
        nav = float(ledger["nav"].iloc[-1]) if ledger is not None and len(ledger) else 100_000.0
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Simulated account value", f"${nav:,.0f}", pct(nav / 100_000 - 1) + " since start")
        from qts.fees import after_fees, settings as _settings
        fee_rate = _settings()["commission_rate"]
        nav_fee = None
        if ledger is not None and len(ledger):
            nav_fee = after_fees(ledger.set_index("date")["nav"], trades, fee_rate)
            c4.metric(f"After {fee_rate:.2%} commission", f"${nav_fee.iloc[-1]:,.0f}",
                      pct(nav_fee.iloc[-1] / 100_000 - 1) + " since start")
        if ledger is not None and len(ledger) > 1:
            c2.metric("Last day", pct(ledger["nav"].iloc[-1] / ledger["nav"].iloc[-2] - 1))
        c3.metric("Positions", len(eng["portfolio"]["shares"]))
        st.caption(f"Started {state['meta'].get('start_date', '')}. The simulation charges spreads and market impact; the "
                   "broker commission is deducted separately (rate from `qts broker status`, or 0.25% by default).")
        if ledger is not None and len(ledger):
            b = bench(str(ledger["date"].iloc[0].date()))
            chart = pd.DataFrame({acct: ledger.set_index("date")["nav"] / 100_000})
            if nav_fee is not None:
                chart[f"{acct} after commission"] = nav_fee / 100_000
            if len(b):
                chart = chart.join(b, how="left").ffill()
            st.subheader("Growth of $1 vs SPY / QQQ")
            line(chart)
            st.subheader("Market regime")
            st.write(f"**{ledger['regime'].iloc[-1].upper()}**")
        dec = []
        if (A / "decisions.jsonl").exists():
            dec = [json.loads(x) for x in (A / "decisions.jsonl").read_text().splitlines() if x.strip()]
        if dec:
            d = dec[-1]
            st.caption(f"Last decision {d.get('date')} ({d.get('reason')}). Triggers: {d.get('why') or 'none'}")
        pend = eng.get("pending")
        st.subheader("Orders queued for the next open (simulation)")
        if pend:
            st.dataframe(pd.Series(pend["targets"], name="target weight").sort_values(ascending=False).to_frame()
                         .style.format("{:.2%}"), width="stretch")
        else:
            st.write("none (the strategy rebalances weekly)")
        st.subheader("Live broker state (details in the My real account tab)")
        if not broker_states:
            st.info("Not connected to a broker for this strategy. See docs/TOSS_SETUP.md.")
        for p in broker_states:
            bs = json.loads(p.read_text())
            broker = p.name.split("__")[0]
            armed = bs.get("armed")
            if armed:
                st.success(f"{broker}: ARMED until {armed['until']} | mode {armed.get('mode', 'sub')}"
                           + (f" | budget ${armed['budget_usd']:,.0f}" if armed.get("mode", "sub") == "sub" else "")
                           + f" | policy {armed['policy']} | sessions {armed.get('sessions', 'regular')}")
            else:
                st.warning(f"{broker}: not armed (no live orders)")
            pos = bs.get("positions", {})
            if pos:
                px = last_prices(tuple(sorted(pos)))
                t = pd.DataFrame({"quantity": pos})
                t["last price"] = px.reindex(t.index)
                t["value $"] = t["quantity"] * t["last price"]
                st.metric("Sub-account value (approx.)", f"${(t['value $'].sum() + (bs.get('cash') or 0)):,.2f}",
                          f"cash ${bs.get('cash') or 0:,.2f}")
                st.dataframe(t.round(4), width="stretch")
            st.caption(f"Mode: {(armed or {}).get('mode', 'sub')} | last executed decision: {bs.get('last_decision')}")
            hist = pd.DataFrame(bs.get("history", []))
            if len(hist):
                st.markdown("**Recent live fills**")
                if "slippage_bps" in hist:
                    sl = pd.to_numeric(hist["slippage_bps"], errors="coerce").dropna()
                    if len(sl):
                        st.caption(f"Average slippage vs. arrival price: {sl.mean():+.1f} bp over {len(sl)} fills")
                st.dataframe(hist.iloc[::-1].head(50), width="stretch", hide_index=True)
            if armed and st.button(f"Disarm {broker} (stop future live orders)", key=f"disarm-{broker}"):
                bs["armed"] = None
                p.write_text(json.dumps(bs, indent=1))
                st.rerun()

# ----------------------------------------------------------------------------- holdings
with tab_hold:
    if tab_hold.open:
        shares = state["engine"]["portfolio"]["shares"]
        if not shares:
            st.info("No simulated positions yet (orders are filled at the next market open).")
        else:
            px = last_prices(tuple(sorted(shares)))
            h = pd.DataFrame({"shares": shares})
            h["price"] = px.reindex(h.index)
            h["value $"] = h["shares"] * h["price"]
            h["weight"] = h["value $"] / nav
            h["theme"] = [TICKER_THEME.get(t, "ETF / cash") for t in h.index]
            if trades is not None and len(trades):
                buys = trades[trades.side == "BUY"].groupby("ticker").agg(first_buy=("date", "min"),
                                                                           avg_buy_price=("price", "mean"))
                h = h.join(buys)
                h["P&L since buy"] = h["price"] / h["avg_buy_price"] - 1
            if cands is not None:
                c = cands.set_index("ticker")
                h = h.join(c[["rank", "p_top", "mu", "cvar", "signals"]])
                h["rank"] = pd.to_numeric(h["rank"], errors="coerce")
                h = h.rename(columns={"p_top": "P(top 20%)", "mu": "E[20d excess]", "cvar": "CVaR 20%",
                                      "signals": "why (model inputs that stand out)"})
            h = h.sort_values("weight", ascending=False).rename_axis("ticker").reset_index()
            h.insert(1, "name", h["ticker"].map(lambda x: _names.get(x, "")))
            table(h, {"price": "{:,.2f}", "value $": "{:,.0f}", "weight": "{:.1%}", "P&L since buy": "{:+.1%}",
                      "P(top 20%)": "{:.0%}", "E[20d excess]": "{:+.2%}", "CVaR 20%": "{:.2%}", "avg_buy_price": "{:,.2f}",
                      "rank": "{:.0f}", "shares": "{:.4f}"}, height=600)
            st.caption("P(top 20%) = model probability that the stock lands in the best two deciles over the next 20 "
                       "trading days; E[20d excess] = expected return relative to the average stock; CVaR = expected loss "
                       "in the worst 20% of outcomes. Reasons refer to the last decision.")

# ----------------------------------------------------------------------------- candidates
with tab_cand:
    if tab_cand.open:
        pv_path = ROOT / "previews" / acct / "latest.csv"
        src = "Latest decision (what the account traded)"
        if pv_path.exists():
            src = st.radio("Show", ["Daily preview (latest close, for the next session)", src], horizontal=True)
        elif (ROOT / "previews" / acct / "targets.csv").exists():
            st.markdown("**What the strategy would hold now**")
            st.dataframe(pd.read_csv(ROOT / "previews" / acct / "targets.csv"), width="stretch", hide_index=True)
        if st.button("Re-evaluate now at live prices", key="cand-refresh"):
            with st.spinner("re-evaluating (a minute or two)..."):
                import subprocess, sys as _sys
                r_ = subprocess.run([_sys.executable, "-m", "qts", "preview", "--provisional", "--strategy", acct],
                                    capture_output=True, text=True)
                st.code((r_.stdout + r_.stderr)[-1500:])
                st.cache_data.clear()
                st.rerun()
        if src.startswith("Daily preview"):
            pv = csv(pv_path)
            mp = ROOT / "previews" / acct / "meta.json"
            meta = json.loads(mp.read_text()) if mp.exists() else {}
            st.caption(f"As of {pv['as_of_close'].iloc[0]}"
                       + (" (PROVISIONAL: live prices, refreshed hourly in the session)" if meta.get("provisional")
                          else " close") + (f" | generated {meta['generated'][:16].replace('T', ' ')} UTC" if meta else "")
                       + ". Read-only: the account trades only on its rebalance days. Targets are statistical 20-trading-"
                       "day expectations, not sell orders.")
            if "price" in pv:
                live = last_prices(tuple(pv["ticker"].head(40)))
                pv["live price"] = pv["ticker"].map(live)
                pv["to target"] = pv["target_20d"] / pv["live price"] - 1
            price_cols = [c for c in ("price", "live price", "entry_limit", "target_20d", "to target", "good_case_20d",
                                      "bad_case_20d") if c in pv]
            ov = [c for c in ("flow", "news", "news_n", "news_headline") if c in pv]
            sc_ = [c for c in ("alpha", "G") if c in pv]
            show = pv[["rank", "ticker"] + sc_ + ["currently_held", "would_hold_weight"] + price_cols +
                      ["p_top", "p_bottom", "mu", "cvar"] + ov +
                      ["signals"]].rename(columns={"p_top": "P(top 20%)", "p_bottom": "P(bottom 20%)",
                                                   "entry_limit": "entry (limit)", "target_20d": "target 20d",
                                                   "good_case_20d": "good case", "bad_case_20d": "bad case",
                                                   "mu": "E[20d excess]", "cvar": "CVaR 20%",
                                                   "would_hold_weight": "would hold", "signals": "why",
                                                   "alpha": "score", "G": "upside/downside",
                                                   "flow": "sector flow", "news": "news", "news_n": "articles",
                                                   "news_headline": "strongest headline"})
            table(show, {"score": "{:+.4f}", "upside/downside": "{:.2f}",
                         "P(top 20%)": "{:.0%}", "P(bottom 20%)": "{:.0%}",
                         "E[20d excess]": "{:+.2%}", "CVaR 20%": "{:.2%}", "would hold": "{:.1%}",
                         "sector flow": "{:+.2f}", "news": "{:+.2f}", "price": "{:,.2f}",
                         "live price": "{:,.2f}", "entry (limit)": "{:,.2f}", "target 20d": "{:,.2f}",
                         "to target": "{:+.1%}", "good case": "{:,.2f}", "bad case": "{:,.2f}"}, height=600)
            st.caption("entry (limit) = the limit price the system would place (0.2% above the last price). target 20d = "
                       "price x (1 + model's expected 20-day return). good / bad case = roughly the best 10% / worst 20% "
                       "outcomes. to target = remaining move from the live price. " + TI.SCORE_NOTE)
            tp, ep = ROOT / "previews" / acct / "targets.csv", ROOT / "previews" / acct / "etfs.csv"
            if tp.exists():
                st.markdown("**What the strategy would hold now** (with exit / re-entry levels for trend-followed ETFs)")
                T = pd.read_csv(tp)
                table(T, {"weight": "{:.1%}", "price": "{:,.2f}", "exit_level": "{:,.2f}"}, height=360, filter_box=False)
            if ep.exists():
                st.markdown("**Leveraged ETF themes**: held when above the 200-day average with positive momentum")
                E_ = pd.read_csv(ep)
                table(E_, {"price": "{:,.2f}", "ma200": "{:,.2f}", "vs_ma200": "{:+.1%}", "momentum": "{:+.1%}",
                           "weight": "{:.1%}"}, height=360, filter_box=False)
            if ov:
                st.caption("sector flow: money concentrating in the stock's group with outperformance (+) or heavy selling "
                           "(-), -1..+1. news: headline sentiment of the last 7 days, -1..+1 (live only, not backtested). "
                           "Both are already included in E[20d excess] and the ranking.")
        elif cands is None:
            st.info("The full candidate list appears after the next decision made with this version.")
        else:
            pol_name = st.selectbox("Instrument policy for the status column", list(POLICIES), index=0)
            pol = POLICIES[pol_name]
            c = cands.copy()
            held = set(state["engine"]["portfolio"]["shares"])

            def status(r):
                ok, why = pol.check_buy(r.ticker)
                if not ok:
                    return f"blocked: {why}"
                if r.target_weight > 0:
                    return "selected"
                return "held (no change)" if r.ticker in held else "not selected by optimizer (risk / turnover / caps)"
            c["status"] = c.apply(status, axis=1)
            c["theme"] = c["ticker"].map(lambda t: TICKER_THEME.get(t, ""))
            ov = [x for x in ("flow", "news", "news_n", "news_headline") if x in c]
            show = c[["rank", "ticker", "theme", "status", "p_top", "p_bottom", "mu", "cvar", "G", "alpha",
                      "target_weight"] + ov + ["signals"]].rename(columns={"flow": "sector flow", "news_n": "articles",
                                                                           "news_headline": "strongest headline",
                "p_top": "P(top 20%)", "p_bottom": "P(bottom 20%)", "mu": "E[20d excess]", "cvar": "CVaR 20%",
                "G": "upside/downside", "alpha": "score", "target_weight": "target weight", "signals": "why"})
            st.caption(f"Decision of {c['decision_date'].iloc[0]}: {len(c)} candidates ranked by the model's score")
            table(show, {"P(top 20%)": "{:.0%}", "P(bottom 20%)": "{:.0%}", "E[20d excess]": "{:+.2%}",
                         "CVaR 20%": "{:.2%}", "upside/downside": "{:.2f}", "score": "{:+.4f}",
                         "target weight": "{:.1%}"}, height=700)
            st.caption("The optimizer does not simply take the top ranks: it balances the score against volatility, "
                       "tail risk (CVaR), correlation with other holdings, trading costs and the 5-10% per-stock cap.")

# ----------------------------------------------------------------------------- orders
with tab_orders:
    if tab_orders.open:
        st.subheader("Simulated trades")
        if trades is not None and len(trades):
            table(trades.iloc[::-1], {"price": "{:,.2f}"}, height=300)
        else:
            st.write("none yet")
        for p in sorted(STATE_DIR.glob(f"*__{acct}__last_plan.json")) if STATE_DIR.exists() else []:
            plan = json.loads(p.read_text())
            st.subheader(f"Latest live plan ({plan['broker']}, decision {plan['decided']}, "
                         f"{'orders SENT' if plan.get('sent') else 'not sent: dry run / not armed / outside window'})")
            if plan["orders"]:
                st.dataframe(pd.DataFrame(plan["orders"]), width="stretch")
            for n in plan["notes"] + plan["errors"]:
                st.write("- " + n)
        if LOG_DIR.exists():
            logs = sorted(LOG_DIR.glob("*.jsonl"))[-5:]
            rows = [json.loads(x) for f in logs for x in f.read_text().splitlines() if x.strip()]
            if rows:
                st.subheader("Broker audit log (latest 5 days)")
                st.dataframe(pd.DataFrame(rows)[["ts", "action"] + [k for k in ("strategy", "order", "error", "response")
                                                                    if k in pd.DataFrame(rows)]].iloc[::-1],
                             width="stretch", height=300)

# ----------------------------------------------------------------------------- all accounts
with tab_all:
    if tab_all.open:
        from qts.gui import compare as C
        srcs = C.paper_sources()
        if not srcs:
            st.info("No paper accounts found.")
        else:
            src_label = st.radio("Accounts from", list(srcs), key="cmp-src",
                                 help="This PC: accounts run by your autopilot. GitHub bot: the repository's accounts, "
                                      "updated every trading day by GitHub Actions (run git pull to refresh). They are "
                                      "separate simulations of the same strategies.")
            P = srcs[src_label]
            st.caption(f"Folder: {P}")
            names = C.accounts(P)
            k1, k2, k3 = st.columns([3, 1, 1])
            from qts.fees import settings as _fs
            cmp_fee = float(_fs()["commission_rate"])
            fee_on = k2.toggle(f"After {cmp_fee:.2%} commission", True, key="cmp-fee")
            align = k3.radio("Start", ["Common date", "Own start"], key="cmp-align",
                             help="Common date: every account from the same day (comparable). Own start: each from its "
                                  "first day (not comparable across start dates).")
            navs_all = C.load_navs(P, names, cmp_fee if fee_on else 0.0)
            if navs_all.empty:
                st.info("No ledgers yet.")
            else:
                st_all = C.stats_table(navs_all)
                default_pick = list(st_all["account"].head(6))
                pick = k1.multiselect("Accounts", names, default=default_pick, key="cmp-pick")
                navs = navs_all[[n for n in pick if n in navs_all]]
                if navs.empty:
                    st.info("Pick at least one account.")
                else:
                    first_dates = navs.apply(lambda s: s.first_valid_index())
                    start = None
                    if align == "Common date":
                        lo, hi = max(first_dates).date(), navs.index[-1].date()
                        start = pd.Timestamp(st.date_input("From", lo, min_value=min(first_dates).date(), max_value=hi,
                                                           key="cmp-from"))
                    b = bench(str(min(first_dates).date()))
                    chart = C.rebase(navs, start)
                    if len(b) and len(chart):
                        bb = b.reindex(b.index.union(chart.index)).ffill().reindex(chart.index)
                        chart = chart.join(bb / bb.iloc[0])
                    st.subheader("Growth of $1" + (f" from {start.date()}" if start is not None else " from each start"))
                    line(chart)
                    spy = b["SPY"] if "SPY" in b else None
                    tbl = C.stats_table(navs, spy, start=start).dropna(axis=1, how="all")
                    st.dataframe(tbl.rename(columns={"ret": "return", "bench": "SPY same days", "excess": "vs SPY",
                                                     "mdd": "max drawdown"}).style.format(
                        {"return": "{:+.2%}", "SPY same days": "{:+.2%}", "vs SPY": "{:+.2%}", "vol": "{:.1%}",
                         "sharpe": "{:.2f}", "max drawdown": "{:.2%}"}, na_rep="-"), width="stretch", hide_index=True)
                    st.caption("Sharpe uses a 4% cash rate and appears after 20 days. Differences over a few weeks are "
                               "mostly noise; a verdict needs 6-12 months.")
                    if len(chart) > 2:
                        dd = chart.apply(lambda s: s / s.cummax() - 1)
                        st.subheader("Drawdown")
                        st.area_chart(dd[[c for c in dd if c in navs]])
            lb = P / "LEADERBOARD.md"
            with st.expander("Leaderboard file (written by the daily run)"):
                st.markdown(lb.read_text() if lb.exists() else "No leaderboard yet.")

# ----------------------------------------------------------------------------- forward research records
with tab_fwd:
    if tab_fwd.open:
        from qts.gui import compare as C
        st.caption("Forward records of research hypotheses (reports/gmacro/GMACRO.md). Each day's signal is written "
                   "once and never revised, so these numbers are out of sample. Signals only: nothing here places "
                   "orders.")
        fsrc = C.forward_sources()
        if not fsrc:
            st.info("No forward records yet. They are written after each US close by the GitHub Actions job "
                    "forward-records (run git pull to fetch them), or locally with `python -m qts.gmacro.forward` and "
                    "`python -m qts.gmacro.forward_stack`.")
        else:
            F = fsrc[st.radio("Records from", list(fsrc), key="fwd-src", horizontal=True)]
            st.caption(f"Folder: {F}")
            pw, ms = C.read_forward(F / "putwrite_vrp"), C.read_forward(F / "macro_stack")
            st.subheader(C.FORWARD["putwrite_vrp"])
            if pw["signals"] is None:
                st.info("No record yet.")
            else:
                sg = pw["signals"]
                r = sg.iloc[-1]
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("VIX", f"{r['vix']:.2f}")
                m2.metric("Forecast realised vol (HAR)", f"{r['har_forecast']:.2f}")
                m3.metric("VRP forecast", f"{r['vrp_forecast']:+.2f}")
                mp = r.get("macro_prior")
                m4.metric("Macro prior for SPY", "-" if pd.isna(mp) else f"{mp:+.2f}")
                nxt_gate = "write puts" if r["vrp_forecast"] > 2 else "stay in T-bills"
                mtxt = "" if pd.isna(mp) else f" Macro rule: {'not bearish' if mp >= 0 else 'bearish'}."
                (st.success if r["vrp_forecast"] > 2 else st.warning)(
                    f"At the next roll the VRP rule would **{nxt_gate}** (VRP forecast {r['vrp_forecast']:+.2f} vs 2).{mtxt}")
                st.caption(f"{len(sg)} recorded days since {sg['date'].iloc[0].date()}; latest close "
                           f"{sg['date'].iloc[-1].date()}. The gate for each close uses the previous day's VRP.")
                if len(sg) > 1:
                    line(sg.set_index("date")[["vix", "har_forecast", "vrp_forecast"]], "vol points", 260)
                if pw["books"] is not None and len(pw["books"]) > 1:
                    st.markdown("**Books (growth of $1)**")
                    line(pw["books"].set_index("date"))
                if pw["report"]:
                    with st.expander("Full record report"):
                        st.markdown(pw["report"])
            st.subheader(C.FORWARD["macro_stack"])
            if ms["targets"] is None:
                st.info("No record yet.")
            else:
                T = ms["targets"]
                last = T["date"].max()
                assets = [c for c in T.columns if c not in ("date", "book", "recorded_at")]
                cur = T[T["date"] == last].set_index("book")[assets].T
                cur = cur[(cur > 0.0005).any(axis=1)].sort_values(cur.columns[0], ascending=False)
                st.caption(f"{T['date'].nunique()} recorded days since {T['date'].min().date()}; latest close "
                           f"{last.date()}. Books trade every 60 trading days from the first record.")
                st.markdown("**Target weights now**")
                import altair as alt
                wl = cur.rename_axis("asset").reset_index().melt("asset", var_name="book", value_name="weight")
                order = list(cur.index)
                st.altair_chart(alt.Chart(wl).mark_bar().encode(
                    y=alt.Y("asset:N", sort=order, title=None), x=alt.X("weight:Q", axis=alt.Axis(format="%")),
                    yOffset="book:N", color=alt.Color("book:N", legend=alt.Legend(orient="top", title=None)),
                    tooltip=["asset", "book", alt.Tooltip("weight:Q", format=".1%")]).properties(
                    height=max(300, 30 * len(cur))), width="stretch")
                if ms["books"] is not None and len(ms["books"]) > 1:
                    st.markdown("**Books (growth of $1)**")
                    line(ms["books"].set_index("date"))
                sgm = ms["signals"]
                if sgm is not None and len(sgm):
                    z = sgm.iloc[-1].drop(labels=[c for c in sgm.columns if c in ("date", "score_top", "score_bottom")
                                                  or c.startswith("w_")])
                    st.markdown("**Leading indicators today (z-score)**")
                    zz = pd.to_numeric(z, errors="coerce").rename("z").rename_axis("signal").reset_index()
                    st.altair_chart(alt.Chart(zz).mark_bar().encode(
                        y=alt.Y("signal:N", sort="-x", title=None), x="z:Q",
                        color=alt.condition("datum.z > 0", alt.value("#4c9be8"), alt.value("#e8774c")),
                        tooltip=["signal", alt.Tooltip("z:Q", format="+.2f")]).properties(height=28 * len(zz) + 20),
                        width="stretch")
                    st.caption("z-score of each raw indicator against its history since 1990. For jobless claims, "
                               "higher means a weaker economy.")
                if ms["report"]:
                    with st.expander("Full record report"):
                        st.markdown(ms["report"])

# ----------------------------------------------------------------------------- research results
with tab_res:
    if tab_res.open:
        from qts.gui import research as RS
        st.caption("Every research report: published ones in the repository's reports/ folder (git pull to update) and "
                   "local runs in ~/QTS/research. New studies appear here automatically. Tables with tickers link to "
                   "TradingView; hover a ticker for its full name. Live forward records are in the Forward research tab.")
        rroots = RS.roots()
        rr = rroots[st.radio("Reports from", list(rroots), key="res-root", horizontal=True)]
        cat = RS.catalog(rr)
        if cat.empty:
            st.info("No reports here yet.")
        else:
            topics = ["All"] + sorted(cat["topic"].unique())
            tsel = st.selectbox("Topic", topics, key="res-topic")
            cv = cat if tsel == "All" else cat[cat["topic"] == tsel]
            st.dataframe(cv, hide_index=True, width="stretch", height=min(420, 38 + 35 * len(cv)),
                         column_config={"updated": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm"),
                                        "tables": st.column_config.NumberColumn("CSV tables beside it")})
            pick = st.selectbox("Open report", list(cv["file"]), key="res-pick",
                                format_func=lambda f: f"{cv.set_index('file').loc[f, 'title']}  ({f})")
            md = rr / pick
            with st.container(border=True):
                for kind, val in RS.pieces(md):
                    if kind == "img":
                        st.image(val)
                    else:
                        st.markdown(val)
            tabs_ = RS.tables(md)
            if tabs_:
                st.markdown("**Tables beside this report**")
                tpick = st.selectbox("Table", [p.name for p in tabs_], key="res-csv")
                T_ = pd.read_csv(md.parent / tpick)
                if len(T_) > 3000:
                    st.caption(f"{len(T_):,} rows; showing the first 3,000.")
                    T_ = T_.head(3000)
                table(T_, height=520)

# ----------------------------------------------------------------------------- models
with tab_models:
    if tab_models.open:
        from qts.gui import models as MD

        @st.cache_data(ttl=3600)
        def _model_catalog():
            return MD.catalog()
        M_ = _model_catalog()
        st.caption("Every registered strategy (model). Backtest numbers are from the published reports (walk-forward, "
                   "2016-2026); paper = the simulated account on this PC since it started. Past results do not "
                   "promise future ones. A strategy name is permanent: changing one means registering a new name.")
        f1, f2, f3 = st.columns([2, 1, 1])
        fams = f1.multiselect("Family", list(dict.fromkeys(M_["family"])), key="mdl-fam")
        nolev = f2.checkbox("No leverage only", key="mdl-nolev")
        feeonly = f3.checkbox("Fee-aware only", key="mdl-fee")
        V_ = M_
        if fams:
            V_ = V_[V_["family"].isin(fams)]
        if nolev:
            V_ = V_[~V_["leveraged"]]
        if feeonly:
            V_ = V_[V_["fee_aware"]]
        cols = ["strategy", "family", "leveraged", "fee_aware", "bt_cagr", "bt_sharpe", "bt_mdd", "paper_since",
                "paper_return", "description"]
        st.dataframe(V_[[c for c in cols if c in V_]], hide_index=True, width="stretch", height=420,
                     column_config={"bt_cagr": st.column_config.NumberColumn("backtest CAGR", format="percent"),
                                    "bt_sharpe": st.column_config.NumberColumn("Sharpe", format="%.2f"),
                                    "bt_mdd": st.column_config.NumberColumn("max drawdown", format="percent"),
                                    "paper_return": st.column_config.NumberColumn("paper return", format="percent"),
                                    "description": st.column_config.TextColumn("what it does", width="large")})
        pick = st.selectbox("Details", list(V_["strategy"]), key="mdl-pick",
                            index=list(V_["strategy"]).index(acct) if acct in list(V_["strategy"]) else 0)
        if pick:
            r = M_.set_index("strategy").loc[pick]
            with st.container(border=True):
                st.markdown(f"### {pick}  \n**{r['family']}**: {r['family_idea']}")
                st.write(r["description"])
                b1, b2, b3, b4 = st.columns(4)
                b1.metric("Backtest CAGR", "-" if pd.isna(r.get("bt_cagr")) else f"{r['bt_cagr']:.1%}")
                b2.metric("Sharpe", "-" if pd.isna(r.get("bt_sharpe")) else f"{r['bt_sharpe']:.2f}")
                b3.metric("Max drawdown", "-" if pd.isna(r.get("bt_mdd")) else f"{r['bt_mdd']:.0%}")
                b4.metric("Paper since start", "-" if pd.isna(r.get("paper_return")) else f"{r['paper_return']:+.1%}",
                          None if pd.isna(r.get("paper_since")) else f"since {r['paper_since']}", delta_color="off")
                st.caption(("Uses 2x/3x ETFs or margin: needs the account policy kr_retail_leveraged_index (Korean "
                            "leveraged-ETF course and deposit). " if r["leveraged"] else "No leverage. ")
                           + ("Toss's 0.25% commission is in its decisions. " if r["fee_aware"] else
                              "Fees are deducted afterwards, not in its decisions. ")
                           + (f"Backtest source: {r['bt_source']}. " if pd.notna(r.get("bt_source")) else "")
                           + (f"Report: {r['report']}" if r["report"] else ""))
                rp = MD.REPO / str(r["report"]) if r["report"] else None
                if rp is not None and rp.exists():
                    with st.expander(f"Open {r['report']}"):
                        from qts.gui import research as RS
                        for kind, val in RS.pieces(rp):
                            st.image(val) if kind == "img" else st.markdown(val)

# ----------------------------------------------------------------------------- settings
with tab_set:
    if tab_set.open:
        from qts import desktop as DK
        from qts.fees import save_settings as _sv2, settings as _st2
        cfg2 = _st2()
        st.subheader("App")
        win = sys.platform == "win32"
        a1, a2 = st.columns(2)
        with a1:
            st.markdown("**Start with Windows**")
            @st.cache_data(ttl=60)
            def _auto_status():
                try:
                    return DK.autostart_status() if win else "off"
                except Exception:
                    return "off"
            cur = _auto_status()
            modes = {"off": "Don't start", "window": "Open the QTS window when I sign in",
                     "background": "Start in the background (open it later from the shortcut)"}
            mode = st.radio("When I sign in to Windows", list(modes), index=list(modes).index(cur),
                            format_func=modes.get, key="set-auto", disabled=not win)
            if win and mode != cur and st.button("Apply", key="set-auto-go"):
                st.success(f"Start with Windows: {modes[DK.set_autostart(mode)]}")
                _auto_status.clear()
            if not win:
                st.caption("Windows only for now.")
        with a2:
            st.markdown("**Shortcuts**")
            st.caption("Adds 'QTS Dashboard' to the desktop and the Start menu. It opens this dashboard in its own "
                       "window (Edge app mode) and starts the server if needed.")
            if st.button("Create desktop and Start-menu shortcuts", key="set-sc", disabled=not win):
                made = DK.install()
                st.success("created: " + ", ".join(str(p) for p in made) if made else "nothing created")
            if st.button("Open the data folder", key="set-open"):
                try:
                    os.startfile(str(DK.HOME)) if win else st.code(str(DK.HOME))
                except Exception as e:
                    st.error(str(e))
            if st.button("Check for updates (git pull)", key="set-pull",
                         help="Fetches the latest code and the GitHub bot's paper accounts. Restart QTS afterwards."):
                import subprocess
                r_ = subprocess.run(["git", "pull", "--ff-only"], cwd=str(DK.REPO), capture_output=True, text=True)
                (st.success if r_.returncode == 0 else st.error)((r_.stdout + r_.stderr)[-800:] or "done")
            if st.button("Quit QTS (stop the dashboard server)", key="set-quit", type="secondary"):
                st.warning("Stopping. Close this window; the shortcut starts it again.")
                import threading
                threading.Timer(1.0, lambda: os._exit(0)).start()

        st.subheader("Background model runner")
        from qts import service as SV
        sv = SV.status()
        others = SV.other_autopilots()
        b1, b2 = st.columns([2, 3])
        with b1:
            if sv:
                st.success(f"Running since {sv['started']} (no window, low priority)")
                if st.button("Stop", key="sv-stop"):
                    st.write(SV.stop())
                    st.rerun()
            elif others:
                st.info(f"A qts autopilot window is running (pid {', '.join(map(str, others))}); it already does this.")
            else:
                st.warning("Not running")
                if st.button("Start", key="sv-start", type="primary"):
                    st.write(SV.start())
                    st.rerun()
            sv_auto = st.toggle("Start it when I sign in to Windows", DK.service_autostart() if win else False,
                                key="sv-auto", disabled=not win)
            if win and sv_auto != DK.service_autostart():
                DK.set_service_autostart(sv_auto)
                st.rerun()
        with b2:
            all_s = accs
            cur_m = [m for m in SV.models() if m in all_s]
            new_m = st.multiselect("Models re-evaluated every hour in the US session", all_s, cur_m, key="sv-models",
                                   help="Each takes about 20-60 s at low priority. All accounts still get their "
                                        "daily paper step after the close.")
            bat = st.toggle("Pause the hourly re-evaluation on battery", bool(cfg2.get("skip_on_battery", True)),
                            key="sv-bat")
            if st.button("Save runner settings", key="sv-save"):
                _sv2(background_models=new_m, skip_on_battery=bat)
                st.success("saved; restart the runner (Stop, Start) to use the new list")
        st.caption("Paper only: it runs the daily paper step and the candidate previews after the close, re-evaluates "
                   "the chosen models at live prices every hour in the US session, refreshes the leveraged-ETF screen, "
                   "the market-intel report (if on) and the monthly stock screen. It never arms a broker or sends "
                   "orders. Below-normal CPU priority, 2 threads, one job at a time; the computer may sleep.")
        with st.expander("Runner log"):
            st.code("\n".join(SV.recent_log(25)) or "(empty)")

        st.subheader("Preferences")
        p1, p2, p3 = st.columns(3)
        p1.caption(f"Strategy account: the sidebar choice is remembered (now {acct}).")
        ivs = {"D": "daily", "W": "weekly", "60": "1 hour", "15": "15 minutes"}
        iv = p2.selectbox("Chart interval", list(ivs), format_func=ivs.get, key="set-iv",
                          index=list(ivs).index(cfg2.get("chart_interval", "D")) if cfg2.get("chart_interval", "D") in ivs else 0)
        wl_txt = p3.text_input("Watchlist (comma-separated)", ", ".join(cfg2.get("watchlist") or []), key="set-wl")
        start_tab = p1.selectbox("Tab shown when the dashboard opens", TABS, key="set-tab",
                                 index=TABS.index(cfg2.get("start_tab")) if cfg2.get("start_tab") in TABS else 0)
        q1, q2, q3 = st.columns(3)
        hr = q1.toggle("Hourly re-evaluation in the US session", bool(cfg2.get("hourly_refresh", True)), key="set-hr")
        it_on = q2.toggle("Hourly market-intel report", bool(cfg2.get("intel_enabled")), key="set-intel")
        scr = q3.toggle("Monthly all-stock screen refresh", bool(cfg2.get("stock_screen_monthly", True)), key="set-scr")
        r1, r2 = st.columns(2)
        ai_max = r1.number_input("AI filing summaries per report (max)", 0, 100, int(cfg2.get("intel_ai_max", 15)),
                                 key="set-aimax")
        ai_models = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
        ai_m = r2.selectbox("AI model for filing summaries", ai_models, key="set-aimodel",
                            index=ai_models.index(cfg2.get("intel_ai_model")) if cfg2.get("intel_ai_model") in ai_models else 0,
                            help="Haiku is about 40x cheaper than Opus, less thorough")
        if st.button("Save preferences", key="set-save2", type="primary"):
            _sv2(start_tab=start_tab, chart_interval=iv, hourly_refresh=hr, intel_enabled=it_on,
                 stock_screen_monthly=scr, intel_ai_max=int(ai_max), intel_ai_model=ai_m,
                 watchlist=[t.strip().upper() for t in wl_txt.split(",") if t.strip()])
            st.success("saved (the autopilot picks it up within a minute)")
            st.rerun()
        st.caption("Commission, news weight and the risk monitor are set in My real account; the kill switch is in "
                   "the sidebar.")

        st.subheader("Connections")
        from qts.config import user_env as _ue2
        conn = [("SEC contact (market intel, stock screen)", "@" in _ue2("SEC_USER_AGENT"),
                 'setx SEC_USER_AGENT "Your Name your@email.com"'),
                ("Claude API key (AI filing summaries)", bool(_ue2("ANTHROPIC_API_KEY")),
                 'setx ANTHROPIC_API_KEY "your-key"  (console.anthropic.com)'),
                ("Alpaca key (real-time news)", bool(_ue2("APCA_API_KEY_ID")), "docs/TOSS_SETUP.md"),
                ("Toss API key (real account)", bool(_ue2("TOSS_CLIENT_ID")), "docs/TOSS_SETUP.md")]
        st.dataframe(pd.DataFrame([dict(connection=a, status="set" if b else "not set", how=("" if b else c))
                                   for a, b, c in conn]), hide_index=True, width="stretch")
        st.caption("Values are never shown here. Set keys in a terminal with setx; QTS reads new values without "
                   "reopening windows.")
