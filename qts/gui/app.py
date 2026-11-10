"""QTS dashboard (Streamlit).  Start with:  python -m qts gui   (opens http://localhost:8501)

Read-only views of the paper accounts and the live broker sub-account, plus two safety controls
(kill switch, disarm). Live orders are never placed from the dashboard.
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

tab_real, tab_over, tab_hold, tab_cand, tab_orders, tab_all = st.tabs(
    ["My real account", "Simulation overview", "Holdings & reasons", "Candidates", "Orders & trades", "All accounts"])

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
                st.session_state["real-snap"] = snapshot(bname, acct)
            snap = st.session_state["real-snap"]
            rows = pd.DataFrame(snap["rows"])
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("US account value", f"${snap['nav']:,.2f}")
            c2.metric("USD cash (buying power)", f"${snap['cash']:,.2f}")
            if len(rows) and rows["pnl"].notna().any():
                c3.metric("Unrealised P&L", f"${rows['pnl'].sum():,.2f}")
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
            st.caption(f"Targets from: {snap['target_source']} | loaded {snap['time'][:19]}")
            if len(rows):
                show = rows[["symbol", "name", "quantity", "avg_price", "last_price", "value", "pnl", "pnl_pct",
                             "weight", "target_weight", "plan"]]
                st.dataframe(show.style.format({"quantity": "{:.6g}", "avg_price": "{:,.2f}", "last_price": "{:,.2f}",
                                                "value": "${:,.2f}", "pnl": "${:,.2f}", "pnl_pct": "{:+.1%}",
                                                "weight": "{:.1%}", "target_weight": "{:.1%}"}, na_rep="-"),
                             use_container_width=True, hide_index=True)
                st.caption("plan = what the next run would do (approximate; `qts broker plan` shows the exact orders).")
        except Exception as e:
            st.error(f"Could not read the account: {e}")


# ----------------------------------------------------------------------------- overview
with tab_over:
    eng = state["engine"]
    nav = float(ledger["nav"].iloc[-1]) if ledger is not None and len(ledger) else 100_000.0
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Simulated account value", f"${nav:,.0f}", pct(nav / 100_000 - 1) + " since start")
    if ledger is not None and len(ledger) > 1:
        c2.metric("Last day", pct(ledger["nav"].iloc[-1] / ledger["nav"].iloc[-2] - 1))
    c3.metric("Positions", len(eng["portfolio"]["shares"]))
    c4.metric("Started", state["meta"].get("start_date", ""))
    if ledger is not None and len(ledger):
        b = bench(str(ledger["date"].iloc[0].date()))
        chart = pd.DataFrame({acct: ledger.set_index("date")["nav"] / 100_000})
        if len(b):
            chart = chart.join(b, how="left").ffill()
        st.subheader("Growth of $1 vs SPY / QQQ")
        st.line_chart(chart)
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
                     .style.format("{:.2%}"), use_container_width=True)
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
            st.dataframe(t.round(4), use_container_width=True)
        st.caption(f"Mode: {(armed or {}).get('mode', 'sub')} | last executed decision: {bs.get('last_decision')}")
        hist = pd.DataFrame(bs.get("history", []))
        if len(hist):
            st.markdown("**Recent live fills**")
            if "slippage_bps" in hist:
                sl = pd.to_numeric(hist["slippage_bps"], errors="coerce").dropna()
                if len(sl):
                    st.caption(f"Average slippage vs. arrival price: {sl.mean():+.1f} bp over {len(sl)} fills")
            st.dataframe(hist.iloc[::-1].head(50), use_container_width=True, hide_index=True)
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
            "rank": "{:.0f}", "shares": "{:.4f}"}, na_rep="-"), use_container_width=True, height=600)
        st.caption("P(top 20%) = model probability that the stock lands in the best two deciles over the next 20 "
                   "trading days; E[20d excess] = expected return relative to the average stock; CVaR = expected loss "
                   "in the worst 20% of outcomes. Reasons refer to the last decision.")

# ----------------------------------------------------------------------------- candidates
with tab_cand:
    pv_path = ROOT / "previews" / acct / "latest.csv"
    src = "Latest decision (what the account traded)"
    if pv_path.exists():
        src = st.radio("Show", ["Daily preview (latest close, for the next session)", src], horizontal=True)
    if src.startswith("Daily preview"):
        pv = csv(pv_path)
        st.caption(f"As of the {pv['as_of_close'].iloc[0]} close. Read-only preview: the account trades only on "
                   f"its weekly rebalance days. 'would hold' = weight it would target if it rebalanced now.")
        show = pv[["rank", "ticker", "currently_held", "p_top", "p_bottom", "mu", "cvar", "would_hold_weight",
                   "signals"]].rename(columns={"p_top": "P(top 20%)", "p_bottom": "P(bottom 20%)",
                                               "mu": "E[20d excess]", "cvar": "CVaR 20%",
                                               "would_hold_weight": "would hold", "signals": "why"})
        st.dataframe(show.style.format({"P(top 20%)": "{:.0%}", "P(bottom 20%)": "{:.0%}",
                                        "E[20d excess]": "{:+.2%}", "CVaR 20%": "{:.2%}", "would hold": "{:.1%}"}),
                     use_container_width=True, height=700, hide_index=True)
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
        show = c[["rank", "ticker", "theme", "status", "p_top", "p_bottom", "mu", "cvar", "G", "alpha",
                  "target_weight", "signals"]].rename(columns={
            "p_top": "P(top 20%)", "p_bottom": "P(bottom 20%)", "mu": "E[20d excess]", "cvar": "CVaR 20%",
            "G": "upside/downside", "alpha": "score", "target_weight": "target weight", "signals": "why"})
        st.caption(f"Decision of {c['decision_date'].iloc[0]}: {len(c)} candidates ranked by the model's score")
        st.dataframe(show.style.format({"P(top 20%)": "{:.0%}", "P(bottom 20%)": "{:.0%}", "E[20d excess]": "{:+.2%}",
                                        "CVaR 20%": "{:.2%}", "upside/downside": "{:.2f}", "score": "{:+.4f}",
                                        "target weight": "{:.1%}"}),
                     use_container_width=True, height=700, hide_index=True)
        st.caption("The optimizer does not simply take the top ranks: it balances the score against volatility, "
                   "tail risk (CVaR), correlation with other holdings, trading costs and the 5-10% per-stock cap.")

# ----------------------------------------------------------------------------- orders
with tab_orders:
    st.subheader("Simulated trades")
    if trades is not None and len(trades):
        st.dataframe(trades.iloc[::-1], use_container_width=True, height=300)
    else:
        st.write("none yet")
    for p in sorted(STATE_DIR.glob(f"*__{acct}__last_plan.json")) if STATE_DIR.exists() else []:
        plan = json.loads(p.read_text())
        st.subheader(f"Latest live plan ({plan['broker']}, decision {plan['decided']}, "
                     f"{'orders SENT' if plan.get('sent') else 'not sent: dry run / not armed / outside window'})")
        if plan["orders"]:
            st.dataframe(pd.DataFrame(plan["orders"]), use_container_width=True)
        for n in plan["notes"] + plan["errors"]:
            st.write("- " + n)
    if LOG_DIR.exists():
        logs = sorted(LOG_DIR.glob("*.jsonl"))[-5:]
        rows = [json.loads(x) for f in logs for x in f.read_text().splitlines() if x.strip()]
        if rows:
            st.subheader("Broker audit log (latest 5 days)")
            st.dataframe(pd.DataFrame(rows)[["ts", "action"] + [k for k in ("strategy", "order", "error", "response")
                                                                if k in pd.DataFrame(rows)]].iloc[::-1],
                         use_container_width=True, height=300)

# ----------------------------------------------------------------------------- all accounts
with tab_all:
    lb = PAPER_DIR / "LEADERBOARD.md"
    st.markdown(lb.read_text() if lb.exists() else "No leaderboard yet.")
