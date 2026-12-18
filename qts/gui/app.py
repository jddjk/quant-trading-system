"""QTS dashboard (Streamlit).  Start with:  python -m qts gui   (opens http://localhost:8501)

Views of the paper accounts and the real broker account, plus controls: kill switch, arm / disarm, strategy
choice and the hold list. Orders themselves are only sent by the autopilot / `qts broker sync`.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from qts.brokers.policy import POLICIES
from qts.config import PAPER_DIR, ROOT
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


# ----------------------------------------------------------------------------- sidebar
st.sidebar.title("QTS")
accs = accounts()
if not accs:
    st.warning(f"No paper accounts in {PAPER_DIR}. Start the autopilot (docs/LOCAL_AUTOPILOT.md) and come back.")
    st.stop()
default = accs.index("v5_deep_100") if "v5_deep_100" in accs else 0
acct = st.sidebar.selectbox("Strategy account", accs, index=default)
A = PAPER_DIR / acct
state = json.loads((A / "state.json").read_text())
ledger = csv(A / "ledger.csv", parse_dates=["date"])
cands = csv(A / "candidates.csv")
trades = csv(A / "trades.csv")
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

tab_real, tab_cand, tab_letf, tab_intel, tab_look, tab_over, tab_hold, tab_orders, tab_all, tab_fwd = st.tabs(
    ["My real account", "Candidates & targets", "Leveraged ETF screener", "Market intel", "Ticker lookup & what-if",
     "Simulation overview", "Holdings & reasons", "Orders & trades", "Compare accounts", "Forward research"])

# ----------------------------------------------------------------------------- leveraged ETF screener
with tab_letf:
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
        st.dataframe(V[[c for c in cols if c in V]].style.format({
            "price": "{:,.2f}", "index_vs_200d": "{:+.1%}", "exp_1m": "{:+.1%}", "p_up_1m": "{:.0%}",
            "target_bear": "{:,.2f}", "target_base": "{:,.2f}", "target_bull": "{:,.2f}", "trend_alive_1m": "{:.0%}",
            "trend_alive_3m": "{:.0%}", "trend_flip_price": "{:,.2f}"}, na_rep="-"),
            width="stretch", hide_index=True, height=650)
        st.caption("bull / base: the price if the index makes a strong (75th percentile) / typical (median) further "
                   "move in its trend direction before the trend ends, reached in about days_bull / days_base "
                   "trading days (these are PEAKS of past trends, i.e. optimistic). bear: the price if the trend "
                   "breaks (index back at its 200-day average) = trend_flip_price; for products against the trend the "
                   "cases are reversed. exp_1m / p_up_1m: average outcome and chance of a gain over the next month in "
                   "similar past situations, after volatility decay. trend_alive: share of similar trends still alive "
                   "after 1 / 3 months.")
    else:
        st.info("No screen yet: click Update now, or run `python -m qts letf`.")

# ----------------------------------------------------------------------------- market intel
with tab_intel:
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
            st.dataframe(G.sort_values(["materiality", "risk_score"], ascending=False)[
                ["ticker", "company", "sector", "class", "mcap $B", "risk_score", "status", "form", "meaning", "tone",
                 "red flags", "AI summary", "url"]], width="stretch", hide_index=True, height=600,
                column_config={"url": st.column_config.LinkColumn("filing"),
                               "mcap $B": st.column_config.NumberColumn(format="%.1f")})
        news = {k: v for k, v in (R.get("news") or {}).items() if not k.startswith("_")}
        if news:
            st.markdown("**News on your holdings and candidates**")
            st.dataframe(pd.DataFrame([dict(ticker=k, score=v["score"], articles=v["n"], headline=v.get("headline"))
                                       for k, v in news.items()]).sort_values("score"), hide_index=True,
                         width="stretch")
        reps = sorted((ROOT / "intel").glob("*/*.md"))[-48:]
        if reps:
            pick = st.selectbox("Past reports", [str(p.relative_to(ROOT / "intel")) for p in reversed(reps)],
                                key="intel-past")
            with st.expander("Open report"):
                st.markdown((ROOT / "intel" / pick).read_text())

# ----------------------------------------------------------------------------- lookup / what-if
with tab_look:
    from qts.paper.lookup import lookup, ranking, what_if
    st.caption(f"Strategy: **{acct}** (change it in the sidebar). The model ranks stocks against each other for the "
               "next 20 trading days and rebalances weekly; it has no target prices.")
    st.subheader("Look up a ticker")
    tk = st.text_input("Ticker", "", key="look-t", placeholder="e.g. NVDA").strip().upper()
    if tk:
        r = lookup(tk, acct)
        if not r["found"]:
            st.warning(f"{tk}: {r['why']}")
        else:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Rank", f"{r['rank']} / {r['of']}")
            c2.metric("P(top 20%)", f"{r['p_top']:.0%}", f"P(bottom 20%) {r['p_bottom']:.0%}", delta_color="off")
            c3.metric("Expected 20-day vs average stock", f"{r['mu']:+.2%}")
            if r["low"] is not None:
                c4.metric("Likely range (~80%)", f"{r['low']:+.1%} .. {r['high']:+.1%}")
            st.write(f"**{r['verdict']}** - {r['lean']}. Theme: {r['theme'] or '-'}. Bad-case loss (CVaR 20%): "
                     f"{r['cvar']:.1%}.")
            if r["signals"]:
                st.write(f"Why: {r['signals']}")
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
                st.dataframe(show.style.format({"quantity": "{:.6g}", "avg_price": "{:,.2f}", "last_price": "{:,.2f}",
                                                "value": "${:,.2f}", "pnl": "${:,.2f}", "pnl_pct": "{:+.1%}",
                                                "pnl_after_fees": "${:,.2f}", "pnl_after_fees_pct": "{:+.1%}",
                                                "weight": "{:.1%}", "target_weight": "{:.1%}"}, na_rep="-"),
                             width="stretch", hide_index=True)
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
                    st.dataframe(rows[[c for c in cols if c in rows]].style.format({
                        "last": "{:,.2f}", "value": "${:,.0f}", "pnl_today": "${:,.0f}", "pnl_today_pct": "{:+.1%}",
                        "pnl_vs_avg_pct": "{:+.1%}", "sigma_live": "{:.0%}", "sigma_20d": "{:.0%}",
                        "exp_1d": "${:,.2f}", "var95_1d": "${:,.0f}", "es95_1d": "${:,.0f}",
                        "reward_risk": "{:+.3f}"}, na_rep="-"), width="stretch", hide_index=True)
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
        st.dataframe(h.sort_values("weight", ascending=False).style.format({
            "price": "{:,.2f}", "value $": "{:,.0f}", "weight": "{:.1%}", "P&L since buy": "{:+.1%}",
            "P(top 20%)": "{:.0%}", "E[20d excess]": "{:+.2%}", "CVaR 20%": "{:.2%}", "avg_buy_price": "{:,.2f}",
            "rank": "{:.0f}", "shares": "{:.4f}"}, na_rep="-"), width="stretch", height=600)
        st.caption("P(top 20%) = model probability that the stock lands in the best two deciles over the next 20 "
                   "trading days; E[20d excess] = expected return relative to the average stock; CVaR = expected loss "
                   "in the worst 20% of outcomes. Reasons refer to the last decision.")

# ----------------------------------------------------------------------------- candidates
with tab_cand:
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
        show = pv[["rank", "ticker", "currently_held", "would_hold_weight"] + price_cols +
                  ["p_top", "p_bottom", "mu", "cvar"] + ov +
                  ["signals"]].rename(columns={"p_top": "P(top 20%)", "p_bottom": "P(bottom 20%)",
                                               "entry_limit": "entry (limit)", "target_20d": "target 20d",
                                               "good_case_20d": "good case", "bad_case_20d": "bad case",
                                               "mu": "E[20d excess]", "cvar": "CVaR 20%",
                                               "would_hold_weight": "would hold", "signals": "why",
                                               "flow": "sector flow", "news": "news", "news_n": "articles",
                                               "news_headline": "strongest headline"})
        st.dataframe(show.style.format({"P(top 20%)": "{:.0%}", "P(bottom 20%)": "{:.0%}",
                                        "E[20d excess]": "{:+.2%}", "CVaR 20%": "{:.2%}", "would hold": "{:.1%}",
                                        "sector flow": "{:+.2f}", "news": "{:+.2f}", "price": "{:,.2f}",
                                        "live price": "{:,.2f}", "entry (limit)": "{:,.2f}", "target 20d": "{:,.2f}",
                                        "to target": "{:+.1%}", "good case": "{:,.2f}", "bad case": "{:,.2f}"},
                                       na_rep="-"),
                     width="stretch", height=600, hide_index=True)
        st.caption("entry (limit) = the limit price the system would place (0.2% above the last price). target 20d = "
                   "price x (1 + model's expected 20-day return). good / bad case = roughly the best 10% / worst 20% "
                   "outcomes. to target = remaining move from the live price.")
        tp, ep = ROOT / "previews" / acct / "targets.csv", ROOT / "previews" / acct / "etfs.csv"
        if tp.exists():
            st.markdown("**What the strategy would hold now** (with exit / re-entry levels for trend-followed ETFs)")
            T = pd.read_csv(tp)
            st.dataframe(T.style.format({"weight": "{:.1%}", "price": "{:,.2f}", "exit_level": "{:,.2f}"}, na_rep="-"),
                         width="stretch", hide_index=True)
        if ep.exists():
            st.markdown("**Leveraged ETF themes**: held when above the 200-day average with positive momentum")
            E_ = pd.read_csv(ep)
            st.dataframe(E_.style.format({"price": "{:,.2f}", "ma200": "{:,.2f}", "vs_ma200": "{:+.1%}",
                                          "momentum": "{:+.1%}", "weight": "{:.1%}"}), width="stretch",
                         hide_index=True)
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
        st.dataframe(show.style.format({"P(top 20%)": "{:.0%}", "P(bottom 20%)": "{:.0%}", "E[20d excess]": "{:+.2%}",
                                        "CVaR 20%": "{:.2%}", "upside/downside": "{:.2f}", "score": "{:+.4f}",
                                        "target weight": "{:.1%}"}),
                     width="stretch", height=700, hide_index=True)
        st.caption("The optimizer does not simply take the top ranks: it balances the score against volatility, "
                   "tail risk (CVaR), correlation with other holdings, trading costs and the 5-10% per-stock cap.")

# ----------------------------------------------------------------------------- orders
with tab_orders:
    st.subheader("Simulated trades")
    if trades is not None and len(trades):
        st.dataframe(trades.iloc[::-1], width="stretch", height=300)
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
