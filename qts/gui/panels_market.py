"""Dashboard tabs: Signal lab, Macro, Market breadth & flows (Streamlit UI; the maths is in signal_lab, macro and
marketwatch, which have no Streamlit and are tested on their own).

app.py calls signal_lab_tab(H), macro_tab(H) and breadth_tab(H), with H giving its helpers: table (sortable HTML
table with ticker links), go (open a ticker tab) and theme.
"""
from __future__ import annotations

import json
import time

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from . import macro as MA
from . import marketwatch as MW
from . import signal_lab as SL
from . import volstress as VS

UP, DOWN, NEUTRAL = "#2e7d32", "#c62828", "#808080"


# --------------------------------------------------------------------------------------------- chart helpers
def _lines(df: pd.DataFrame, y: str = "value", height: int = 260, fmt: str = ",.2f", rule: float | None = None,
           zero: bool = False, title: str | None = None, vline=None):
    d = df.copy()
    d.index.name = "date"
    long = d.reset_index().melt("date", var_name="series", value_name=y).dropna()
    if long.empty:
        st.caption("no data")
        return
    ch = alt.Chart(long).mark_line(strokeWidth=1.6).encode(
        x=alt.X("date:T", title=None), y=alt.Y(f"{y}:Q", scale=alt.Scale(zero=zero), title=y, axis=alt.Axis(format=fmt)),
        color=alt.Color("series:N", legend=alt.Legend(orient="bottom", title=None, columns=4)) if d.shape[1] > 1
        else alt.value("#4c78a8"),
        tooltip=["date:T", "series:N", alt.Tooltip(f"{y}:Q", format=fmt)]).add_params(_zoom())
    if rule is not None:
        ch = ch + alt.Chart(pd.DataFrame({"r": [rule]})).mark_rule(strokeDash=[4, 4], color=NEUTRAL).encode(y="r:Q")
    if vline is not None:
        ch = ch + alt.Chart(pd.DataFrame({"d": [pd.Timestamp(vline)]})).mark_rule(color="#f2a900").encode(x="d:T")
    st.altair_chart(ch.properties(height=height, title=title or ""), width="stretch")


def _zoom():
    """Drag to pan, Shift + wheel to zoom the dates (a plain wheel scrolls the page, not the chart)."""
    return alt.selection_interval(bind="scales", encodings=["x"], zoom="wheel![event.shiftKey]")


def _bars(df: pd.DataFrame, x: str, y: str, height: int = 260, fmt: str = "+.2%", horizontal: bool = False,
          sort=None, tooltip=None, highlight: str | None = None, title: str | None = None):
    d = df.copy()
    d["_c"] = np.where(d[y] >= 0, UP, DOWN)
    if highlight and highlight in d:
        d["_c"] = np.where(d[highlight], "#f2a900", d["_c"])
    tips = tooltip or [x, alt.Tooltip(f"{y}:Q", format=fmt)]
    if horizontal:
        enc = dict(y=alt.Y(f"{x}:N", sort=sort or "-x", title=None, axis=alt.Axis(labelLimit=280, labelOverlap=False)), x=alt.X(f"{y}:Q", axis=alt.Axis(format=fmt), title=y))
    else:
        enc = dict(x=alt.X(f"{x}:O", sort=sort, title=x), y=alt.Y(f"{y}:Q", axis=alt.Axis(format=fmt), title=y))
    ch = alt.Chart(d).mark_bar().encode(color=alt.Color("_c:N", scale=None), tooltip=tips, **enc)
    st.altair_chart(ch.properties(height=height, title=title or ""), width="stretch")


def _heat(c: pd.DataFrame, labels: dict | None = None, height: int = 460, fmt: str = ".2f", domain=(-1, 1)):
    labels = labels or {}
    d = c.copy()
    d.index = [labels.get(i, i) for i in d.index]
    d.columns = [labels.get(i, i) for i in d.columns]
    order = list(d.columns)
    long = d.reset_index(names="a").melt("a", var_name="b", value_name="v").dropna()
    base = alt.Chart(long).encode(x=alt.X("b:N", sort=order, title=None, axis=alt.Axis(labelAngle=-40, labelLimit=160)),
                                  y=alt.Y("a:N", sort=order, title=None, axis=alt.Axis(labelLimit=200)))
    rect = base.mark_rect().encode(color=alt.Color("v:Q", scale=alt.Scale(scheme="redblue", domain=list(domain)),
                                                   legend=alt.Legend(title=None)),
                                   tooltip=["a:N", "b:N", alt.Tooltip("v:Q", format=fmt)])
    text = base.mark_text(fontSize=10).encode(text=alt.Text("v:Q", format=fmt),
                                              color=alt.condition(abs(alt.datum.v) > 0.6, alt.value("white"),
                                                                  alt.value("black")))
    big = len(order) <= 16
    st.altair_chart((rect + text if big else rect).properties(height=height), width="stretch")


def _age(ts) -> str:
    if not ts:
        return "never"
    s = time.time() - float(ts)
    return f"{s / 60:.0f} min ago" if s < 5400 else f"{s / 3600:.1f} h ago" if s < 172800 else f"{s / 86400:.0f} days ago"


def _refresh_line(parts: list[str], label: str):
    """Start the background refresh of stale parts and say how fresh each part is."""
    try:
        busy = MW.ensure(parts)
    except Exception as e:  # noqa: BLE001
        busy = []
        st.caption(f"background refresh could not start: {e}")
    stt = MW.status()
    bits = []
    names = {"live": "live quotes", "daily": "daily prices", "constituents": "S&P 500 members", "fred": "FRED",
             "macro_market": "market history", "cftc": "CFTC positions", "vix_futures": "VIX futures"}
    for p in parts:
        s = stt.get(p, {})
        txt = f"{names.get(p, p)}: {_age(s.get('ok_ts'))}"
        if p in busy or s.get("running"):
            txt += " (updating)"
        elif s.get("error"):
            txt += " (last try failed)"
        bits.append(txt)
    st.caption(f"{label} · " + " · ".join(bits))
    errs = {p: stt[p]["error"] for p in parts if stt.get(p, {}).get("error")}
    if errs:
        with st.expander("Data source problems"):
            for p, e in errs.items():
                st.write(f"**{names.get(p, p)}**: {e}")
    return busy


# ============================================================================================ signal lab
@st.cache_resource(ttl=6 * 3600, show_spinner="loading prices and computing signals...")
def _universe(kind: str, stamp: int):
    return SL.model_universe() if kind == "model" else SL.all_us_universe()


def _custom_sigs(U: dict, custom: tuple) -> dict:
    out = {}
    for spec in custom:
        d = json.loads(spec)
        try:
            out[d["name"]] = SL.custom(d["kind"], U["close"], U.get("volume"), d["n"], d.get("m", 60))
        except Exception:
            pass
    return out


def _sigs(kind: str, custom: tuple, start: str | None) -> tuple[dict, pd.DataFrame]:
    U = _universe(kind, int(time.time() // (6 * 3600)))
    s = dict(U["signals"])
    s.update(_custom_sigs(U, custom))
    c = U["close"]
    if start:
        s = {k: v.loc[start:] for k, v in s.items()}
        c = c.loc[start:]
    return s, c


@st.cache_data(max_entries=24, show_spinner="testing the mix...")
def _lab(kind: str, spec: str, custom: tuple, h: int, how: str, start: str | None, q: int) -> dict:
    s, c = _sigs(kind, custom, start)
    sp = json.loads(spec)
    use = {k: SL.smooth(s[k], v["smooth"]) for k, v in sp.items() if k in s}
    comp = SL.composite(use, {k: v["weight"] for k, v in sp.items() if k in use}, how)
    fwd = SL.fwd_returns(c, h)
    ic = SL.ic_series(comp, fwd)
    stats = SL.ic_stats(ic, h)
    summ, curve = SL.quantiles(comp, fwd, h, q)
    dec = SL.decay(comp, c)
    top, bot, d = SL.latest(comp, 20)
    return dict(ic=ic, stats=stats, summ=summ, curve=curve, decay=dec, top=top, bot=bot, date=d)


@st.cache_data(max_entries=12, show_spinner="scoring every signal...")
def _each(kind: str, names: tuple, custom: tuple, h: int, start: str | None, every: int) -> pd.DataFrame:
    s, c = _sigs(kind, custom, start)
    fwd = SL.fwd_returns(c, h)
    rows = []
    for k in names:
        if k not in s:
            continue
        x = s[k].iloc[::every]
        st_ = SL.ic_stats(SL.ic_series(x, fwd.reindex(x.index)), h, every)
        g, desc = SL.DESC.get(k, ("custom", "your signal"))
        rows.append(dict(signal=k, group=g, description=desc, mean_ic=st_["mean"], t_stat=st_["t"],
                         ir_annual=st_["ir_ann"], hit_rate=st_["hit"], dates=st_["n"]))
    return pd.DataFrame(rows).sort_values("t_stat", key=lambda x: -x.abs()) if rows else pd.DataFrame()


@st.cache_data(max_entries=12, show_spinner=False)
def _corr(kind: str, names: tuple, custom: tuple, start: str | None) -> pd.DataFrame:
    s, _ = _sigs(kind, custom, start)
    return SL.signal_corr({k: s[k] for k in names if k in s})


@st.cache_data(max_entries=12, show_spinner=False)
def _grid(kind: str, a: str, b: str, custom: tuple, h: int, start: str | None) -> pd.DataFrame:
    s, c = _sigs(kind, custom, start)
    return SL.two_way(s[a], s[b], SL.fwd_returns(c, h), h)


@st.cache_data(max_entries=12, show_spinner="fitting weights...")
def _fit(kind: str, names: tuple, custom: tuple, h: int, split: float, method: str, start: str | None, how: str):
    s, c = _sigs(kind, custom, start)
    r = SL.fit_weights({k: s[k] for k in names if k in s}, c, h, split, method, how=how)
    return dict(weights=r["weights"], in_sample=r["in_sample"], out_of_sample=r["out_of_sample"], ic=r["ic"],
                cut=r["cut"])


def _default_mix(names: list[str]) -> pd.DataFrame:
    start = {"mom12_1": 1.0, "rev5": 0.5, "vol20": -0.5}
    rows = [dict(use=k in start, signal=k, weight=start.get(k, 1.0), smooth=1,
                 group=SL.DESC.get(k, ("custom", ""))[0], description=SL.DESC.get(k, ("", "your signal"))[1])
            for k in names]
    df = pd.DataFrame(rows)
    df["_o"] = (~df["use"]).astype(int)
    return df.sort_values(["_o", "group", "signal"]).drop(columns="_o").reset_index(drop=True)


def signal_lab_tab(H):
    st.caption("Mix stock signals with your own weights and test whether the mix ranks stocks by their next returns "
               "(stock against stock on the same day, like the models). IC = rank correlation between the score and "
               "the next H-day return; above ~0.03 with |t| > 2 is worth a look. Close-to-close returns, no fees: "
               "in-sample numbers are optimistic.")
    c1, c2, c3, c4, c5 = st.columns([3, 1, 1, 1, 1])
    uni = c1.radio("Stocks", ["The models' 100 stocks (all 43 model signals)",
                              "1,500 most traded US stocks (price and volume signals, local daily data)"],
                   key="sl-uni", horizontal=True)
    kind = "model" if uni.startswith("The models") else "allus"
    h = c2.selectbox("Horizon (days)", [1, 5, 10, 20, 60], index=3, key="sl-h")
    how = c3.selectbox("Normalise", ["rank", "z"], key="sl-how",
                       help="rank: each signal's percentile among the stocks that day; z: its z-score (clipped at 3)")
    win = c4.selectbox("History", ["all", "10 years", "5 years", "2 years"], key="sl-win")
    q = c5.selectbox("Buckets", [3, 5, 10], index=1, key="sl-q")
    if kind == "allus":
        from qts.research import stock_data as SD
        if not list((SD.DATA / "prices").glob("chunk_*.parquet")):
            st.info("No local all-US price data yet: it comes with the all-US stock screen "
                    "(`python -m qts.research.stock_data prices`, about an hour).")
            return
    try:
        U = _universe(kind, int(time.time() // (6 * 3600)))
    except Exception as e:  # noqa: BLE001
        st.error(f"Could not load the data: {e}")
        return
    last = U["close"].index[-1]
    start = None if win == "all" else str((last - pd.DateOffset(years=int(win.split()[0]))).date())
    custom = tuple(st.session_state.get(f"sl-custom-{kind}", []))
    names = list(U["signals"]) + [json.loads(x)["name"] for x in custom]
    st.caption(f"{U['name']}, prices to {last:%Y-%m-%d}." + (
        " Chosen by recent trading volume among stocks listed today (delisted ones are missing), so the past "
        "looks a little better than it was." if kind == "allus" else ""))

    bkey, vkey = f"sl-base-{kind}", f"sl-ver-{kind}"
    if bkey not in st.session_state or set(st.session_state[bkey]["signal"]) != set(names):
        old = st.session_state.get(bkey)
        base = _default_mix(names)
        if old is not None:
            keep = old.set_index("signal")
            for i, r in base.iterrows():
                if r["signal"] in keep.index:
                    base.loc[i, ["use", "weight", "smooth"]] = keep.loc[r["signal"], ["use", "weight", "smooth"]].values
        st.session_state[bkey] = base
    ver = st.session_state.setdefault(vkey, 0)
    left, right = st.columns([2, 3], gap="medium")
    with left:
        st.markdown("**Your mix**: tick signals, set weights (negative = the opposite bet), smooth over N days")
        ed = st.data_editor(
            st.session_state[bkey], key=f"sl-ed-{kind}-{ver}", hide_index=True, height=420, width="stretch",
            disabled=["signal", "group", "description"],
            column_config={"use": st.column_config.CheckboxColumn("use", width="small"),
                           "weight": st.column_config.NumberColumn("weight", min_value=-3.0, max_value=3.0,
                                                                   step=0.25, format="%+.2f", width="small"),
                           "smooth": st.column_config.NumberColumn("smooth", min_value=1, max_value=60, step=1,
                                                                   help="average the signal over N days", width="small"),
                           "signal": st.column_config.TextColumn(width="small")})
        b1, b2 = st.columns(2)
        if b1.button("Clear the mix", key=f"sl-clear-{kind}", width="stretch"):
            st.session_state[bkey] = _default_mix(names).assign(use=False)
            st.session_state[vkey] = ver + 1
            st.rerun()
        if b2.button("Reset to the example", key=f"sl-reset-{kind}", width="stretch"):
            st.session_state[bkey] = _default_mix(names)
            st.session_state[vkey] = ver + 1
            st.rerun()
        with st.expander("Build your own signal"):
            k1, k2 = st.columns(2)
            ck = k1.selectbox("Type", list(SL.CUSTOM_KINDS), key=f"sl-ck-{kind}")
            n = k2.slider("N days", 2, 252, 20, key=f"sl-cn-{kind}")
            m = st.slider("M days (volume only)", 5, 252, 60, key=f"sl-cm-{kind}") if ck.startswith("volume") else 60
            st.caption(SL.CUSTOM_KINDS[ck])
            nm = st.text_input("Name", f"{ck.split()[0].lower().replace(':', '')}_{n}" +
                               (f"_{m}" if ck.startswith("volume") else ""), key=f"sl-cname-{kind}")
            if st.button("Add to the list", key=f"sl-cadd-{kind}"):
                lst = [x for x in st.session_state.get(f"sl-custom-{kind}", []) if json.loads(x)["name"] != nm]
                lst.append(json.dumps(dict(name=nm, kind=ck, n=n, m=m)))
                st.session_state[f"sl-custom-{kind}"] = lst
                new = pd.DataFrame([dict(use=True, signal=nm, weight=1.0, smooth=1, group="custom",
                                         description=SL.CUSTOM_KINDS[ck])])
                old = st.session_state[bkey]
                st.session_state[bkey] = pd.concat([new, old[old["signal"] != nm]], ignore_index=True)
                st.session_state[vkey] = ver + 1
                st.rerun()
    st.session_state[bkey] = ed
    sel = ed[ed["use"] & (ed["weight"].fillna(0) != 0)]
    spec = json.dumps({r["signal"]: dict(weight=float(r["weight"]), smooth=int(r["smooth"] or 1))
                       for _, r in sel.iterrows()}, sort_keys=True)
    with right:
        if not len(sel):
            st.info("Tick at least one signal with a non-zero weight.")
        else:
            R = _lab(kind, spec, custom, h, how, start, q)
            s_ = R["stats"]
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Mean IC", f"{s_['mean']:+.3f}" if s_["mean"] == s_["mean"] else "–")
            m2.metric("t-stat", f"{s_['t']:+.1f}" if s_["t"] == s_["t"] else "–",
                      help="counts only one independent observation per H days (windows overlap)")
            m3.metric("IR (annual)", f"{s_['ir_ann']:+.2f}" if s_["ir_ann"] == s_["ir_ann"] else "–")
            m4.metric("Days IC > 0", f"{s_['hit']:.0%}" if s_["hit"] == s_["hit"] else "–")
            ls = (R["summ"]["mean_return"].iloc[-1] - R["summ"]["mean_return"].iloc[0]) if len(R["summ"]) else np.nan
            m5.metric(f"Top - bottom / {h}d", f"{ls:+.2%}" if ls == ls else "–")
            verdict = ("looks useful" if s_["t"] > 2 and s_["mean"] > 0.02 else
                       "points the wrong way (flip the weights)" if s_["t"] < -2 else "is not distinguishable from noise")
            st.markdown(f"This mix **{verdict}** at {h} days.")
            t1, t2 = st.columns(2)
            with t1:
                ric = R["ic"].rolling(126, min_periods=40).mean().rename("6-month mean IC").to_frame()
                _lines(ric, "IC", 230, ".2f", rule=0.0, title="Rolling IC (6 months)")
            with t2:
                if len(R["summ"]):
                    _bars(R["summ"].assign(bucket=R["summ"]["quantile"].astype(str)), "bucket", "vs_average", 230,
                          sort=None, title=f"Next {h} days vs the average, by score bucket (1 = lowest)")
            t3, t4 = st.columns(2)
            with t3:
                if len(R["curve"]):
                    _lines(R["curve"].rename("top minus bottom bucket").to_frame(), "growth of $1", 230, ".2f",
                           rule=1.0, title="Long top bucket, short bottom bucket (no fees)")
            with t4:
                _bars(R["decay"].assign(**{"days ahead": R["decay"]["horizon"].astype(str)}), "days ahead", "mean_ic", 230, fmt="+.3f",
                      sort=None, tooltip=["horizon", alt.Tooltip("mean_ic:Q", format="+.3f"),
                                          alt.Tooltip("t:Q", format="+.1f")], title="Mean IC by horizon (days)")
    if len(sel):
        st.markdown(f"**Today's scores** ({R['date']:%Y-%m-%d}): highest and lowest of the mix")
        a, b = st.columns(2)
        with a:
            H.table(R["top"].rename("score").rename_axis("ticker").reset_index(), {"score": "{:+.3f}"},
                    height=300, filter_box=False)
        with b:
            H.table(R["bot"].rename("score").rename_axis("ticker").reset_index(), {"score": "{:+.3f}"},
                    height=300, filter_box=False)

    st.divider()
    x1, x2, x3 = st.tabs(["Every signal on its own", "How signals relate", "Fit weights from history"])
    with x1:
        st.caption(f"Each signal alone at {h} days, sorted by |t|. Positive IC: higher value, higher next return.")
        every = 2 if kind == "model" else 3
        E = _each(kind, tuple(names), custom, h, start, every)
        if len(E):
            H.table(E, {"mean_ic": "{:+.3f}", "t_stat": "{:+.1f}", "ir_annual": "{:+.2f}", "hit_rate": "{:.0%}"},
                    height=420)
            _bars(E.head(25), "signal", "mean_ic", max(260, 20 * len(E.head(25))), fmt="+.3f", horizontal=True,
                  tooltip=["signal", "description", alt.Tooltip("mean_ic:Q", format="+.3f"),
                           alt.Tooltip("t_stat:Q", format="+.1f")], title="Mean IC (25 strongest by |t|)")
    with x2:
        pick = st.multiselect("Signals", names, default=list(sel["signal"])[:12] if len(sel) > 1 else
                              ["mom12_1", "ret63", "ret5", "vol20", "beta", "rvol", "hi52_prox", "dollar_vol"],
                              key=f"sl-cp-{kind}")
        if len(pick) > 1:
            C = _corr(kind, tuple(pick), custom, start)
            st.caption("Average rank correlation between signals across stocks. Two signals near +1 or -1 measure "
                       "the same thing, so weighting both mostly doubles one bet.")
            _heat(C, height=max(260, 32 * len(pick)))
        g1, g2 = st.columns(2)
        a_ = g1.selectbox("Signal A (rows)", names, index=names.index("mom12_1") if "mom12_1" in names else 0,
                          key=f"sl-ga-{kind}")
        b_ = g2.selectbox("Signal B (columns)", names, index=names.index("vol20") if "vol20" in names else 1,
                          key=f"sl-gb-{kind}")
        if a_ != b_:
            G = _grid(kind, a_, b_, custom, h, start)
            if len(G):
                st.caption(f"Next {h}-day return vs that day's average, for each fifth of A (1 = lowest) and of B. "
                           "A pattern along one axis only means that signal alone matters; a corner standing out "
                           "means the combination does.")
                ch = alt.Chart(G).mark_rect().encode(
                    x=alt.X("qb:O", title=f"{b_} fifth", axis=alt.Axis(labelAngle=0)), y=alt.Y("qa:O", title=f"{a_} fifth", sort="descending"),
                    color=alt.Color("r:Q", scale=alt.Scale(scheme="redyellowgreen", domainMid=0),
                                    legend=alt.Legend(format="+.1%", title=None)),
                    tooltip=[alt.Tooltip("r:Q", format="+.2%"), "n:Q"])
                tx = alt.Chart(G).mark_text().encode(x="qb:O", y=alt.Y("qa:O", sort="descending"),
                                                     text=alt.Text("r:Q", format="+.1%"))
                st.altair_chart((ch + tx).properties(height=300), width="stretch")
    with x3:
        f1, f2, f3 = st.columns(3)
        fit_names = f1.multiselect("Signals to weight", names, default=list(sel["signal"]) or ["mom12_1", "vol20"],
                                   key=f"sl-fn-{kind}")
        method = f2.selectbox("Method", ["ic", "max IR"], key=f"sl-fm-{kind}",
                              help="ic: weight = each signal's mean IC. max IR: also uses how the signals' ICs move "
                                   "together (shrunk half-way, a plain inverse overfits)")
        split = f3.slider("Fit on the first", 0.3, 0.9, 0.6, 0.05, format="%.2f", key=f"sl-fs-{kind}",
                          help="share of history used to fit; the rest is the out-of-sample test")
        if len(fit_names) >= 1:
            try:
                F = _fit(kind, tuple(fit_names), custom, h, split, method, start, how)
            except ValueError as e:
                st.info(str(e))
                F = None
            if F:
                ins, oos = F["in_sample"], F["out_of_sample"]
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("IC, fit period", f"{ins['mean']:+.3f}")
                k2.metric("IC, after", f"{oos['mean']:+.3f}", f"{oos['mean'] - ins['mean']:+.3f}")
                k3.metric("t, after", f"{oos['t']:+.1f}" if oos["t"] == oos["t"] else "–")
                k4.metric("Split date", f"{F['cut']:%Y-%m-%d}")
                w = F["weights"].rename("weight").reset_index().rename(columns={"index": "signal"})
                _bars(w, "signal", "weight", 220, fmt="+.2f", horizontal=True, title="Fitted weights")
                _lines(F["ic"].rolling(52, min_periods=20).mean().rename("IC (rolling)").to_frame(), "IC", 220, ".2f",
                       rule=0.0, vline=F["cut"], title="Fitted mix: IC over time (yellow line: end of the fit period)")
                st.caption("If the IC after the split date is much lower than during the fit, the weights mostly fit "
                           "noise.")
                if st.button("Use these weights in my mix", key=f"sl-fuse-{kind}"):
                    base = st.session_state[bkey].copy()
                    base["use"] = base["signal"].isin(fit_names)
                    for k, v in F["weights"].items():
                        base.loc[base["signal"] == k, "weight"] = float(round(v * len(fit_names), 2))
                    st.session_state[bkey] = base
                    st.session_state[vkey] = ver + 1
                    st.rerun()


# ============================================================================================ macro
@st.cache_data(ttl=60, show_spinner=False)
def _macro_data(stamp: str):
    fred = MA.load_fred()
    close = MA.load_market()
    lv = MW.live()
    if lv and "close" in lv:
        close = MA.with_live(close, lv["close"])
    return fred, close


def _macro_stamp() -> str:
    st_ = MW.status()
    return ",".join(str(st_.get(p, {}).get("ok_ts", 0)) for p in ("fred", "macro_market", "live"))


DEFAULT_REL = ["^SPX", "^NDX", "^KS11", "DGS10", "DGS2", "T10Y2Y", "BAA10Y", "^VIX", "DX-Y.NYB", "USDKRW=X", "CL=F",
               "GC=F", "HG=F", "net_liq", "BTC-USD"]


def _label(k: str) -> str:
    return f"{MA.INDICATORS[k][0]} ({k})" if k in MA.INDICATORS else k


def macro_tab(H):
    view = st.segmented_control("View", ["Board & relationships", "Volatility & credit stress"],
                                default="Board & relationships", key="ma-view", label_visibility="collapsed")
    if view == "Volatility & credit stress":
        return stress_view(H)
    busy = _refresh_line(["live", "macro_market", "fred"], "Macro data")
    auto = st.toggle("Refresh every minute while this tab is open", True, key="ma-auto")

    @st.fragment(run_every=60 if auto else None)
    def _board():
        if auto:
            MW.ensure(["live"])
        fred, close = _macro_data(_macro_stamp())
        if not fred and close.empty:
            st.info("Loading macro data in the background (first time: about a minute)..."
                    if busy else "No macro data yet.")
            return
        B = MA.board(fred, close)
        groups = st.pills("Groups", MA.GROUPS, selection_mode="multi", default=MA.GROUPS, key="ma-groups")
        B = B[B["group"].isin(groups or MA.GROUPS)]
        B["_g"] = B["group"].map({g: i for i, g in enumerate(MA.GROUPS)})
        B = B.sort_values(["_g"]).reset_index(drop=True)
        D = pd.DataFrame({
            "group": B["group"], "indicator": B["indicator"],
            "value": [MA.fmt_value(v, u) for v, u in zip(B["value"], B["unit"])],
            **{lab: [MA.fmt_change(v, k, u) for v, k, u in zip(B[c], B["kind"], B["unit"])]
               for c, lab in (("d1", "1 day"), ("w1", "1 week"), ("m1", "1 month"), ("y1", "1 year"))},
            "z (3y)": B["z3y"].round(2), "percentile (10y)": B["pct10y"],
            "last year": B["spark"], "as of": B["as_of"].dt.strftime("%Y-%m-%d"), "source": B["source"]})
        num = B[["d1", "w1", "m1", "y1"]].set_axis(["1 day", "1 week", "1 month", "1 year"], axis=1)

        def _col(df):
            out = pd.DataFrame("", index=df.index, columns=df.columns)
            for c in num:
                out[c] = np.where(num[c] > 0, f"color:{UP}", np.where(num[c] < 0, f"color:{DOWN}", ""))
            out["z (3y)"] = np.where(B["z3y"].abs() >= 2, "font-weight:bold", "")
            return out
        ev = st.dataframe(D.style.apply(_col, axis=None).format({"z (3y)": "{:+.2f}"}, na_rep=""), hide_index=True, width="stretch",
                          height=min(36 * len(D) + 40, 900), on_select="rerun", selection_mode="single-row",
                          key="ma-board",
                          column_config={"last year": st.column_config.LineChartColumn("last year", width="small"),
                                         "percentile (10y)": st.column_config.ProgressColumn(
                                             "percentile (10y)", min_value=0, max_value=1, format="percent"),
                                         "indicator": st.column_config.TextColumn(width="medium")})
        st.caption("Rates, spreads and indicators in % change by basis points (bp); prices by percent. z (3y): "
                   "distance from the 3-year average in standard deviations (bold beyond 2). Percentile: where today "
                   "sits in the last 10 years. Market rows include today's live quote; FRED rows are the latest "
                   "published value. Click a row for its chart.")
        rows = (ev.selection.rows if ev and getattr(ev, "selection", None) else []) or []
        if rows:
            k = B.loc[rows[0], "key"]
            s = MA.series(k, fred, close)
            rng = st.segmented_control("Range", ["1y", "3y", "10y", "all"], default="3y", key="ma-rng")
            if rng != "all":
                s = s[s.index > s.index[-1] - pd.DateOffset(years=int(rng[:-1]))]
            _lines(s.rename(MA.INDICATORS[k][0]).to_frame(), MA.INDICATORS[k][6] or "value", 300,
                   rule=float(s.mean()), title=f"{MA.INDICATORS[k][0]} (dashed: average of the range)")
            if MA.INDICATORS[k][2] == "yf" and st.button(f"Open {k} as a ticker tab", key="ma-open"):
                H.go(k)

    _board()
    st.divider()
    st.subheader("How macro indicators move together")
    fred, close = _macro_data(_macro_stamp())
    keys = [k for k in MA.INDICATORS if len(MA.series(k, fred, close))]
    r1, r2, r3 = st.tabs(["Correlation map", "Pair explorer", "Does it predict stocks?"])
    with r1:
        a1, a2, a3, a4 = st.columns([4, 1, 1, 1])
        pick = a1.multiselect("Indicators", keys, default=[k for k in DEFAULT_REL if k in keys], format_func=_label,
                              key="ma-rel-pick")
        freq = a2.selectbox("Frequency", list(MA.FREQS), index=1, key="ma-rel-f")
        tr = a3.selectbox("Compare", ["change", "level", "z-score"], key="ma-rel-t",
                          help="change: co-movement of weekly/monthly moves (the usual choice). level: trends dominate "
                               "and almost everything looks correlated. z-score: level vs its 3-year history")
        yrs = a4.selectbox("Years", [1, 3, 5, 10, 20], index=3, key="ma-rel-y")
        if len(pick) > 1:
            Fm = MA.frame(pick, fred, close, freq, yrs)
            T = MA.transform(Fm, tr, freq)
            C = MA.corr(T)
            _heat(C, {k: MA.INDICATORS[k][0][:28] for k in pick}, height=max(300, 30 * len(pick)))
            iu = np.triu_indices(len(C), 1)
            pairs = pd.DataFrame({"a": C.index[iu[0]], "b": C.columns[iu[1]], "corr": C.values[iu]}).dropna()
            if yrs > 1:
                T1 = T[T.index > T.index[-1] - pd.DateOffset(years=1)]
                C1 = MA.corr(T1, min_periods=10)
                pairs["last_year"] = [C1.loc[a, b] if a in C1 and b in C1 else np.nan for a, b in zip(pairs.a, pairs.b)]
                pairs["shift"] = pairs["last_year"] - pairs["corr"]
            pairs["a"], pairs["b"] = pairs["a"].map(_label), pairs["b"].map(_label)
            c_1, c_2 = st.columns(2)
            with c_1:
                st.markdown("**Strongest pairs**")
                st.dataframe(pairs.reindex(pairs["corr"].abs().sort_values(ascending=False).index).head(12).round(2),
                             hide_index=True, width="stretch")
            if "shift" in pairs:
                with c_2:
                    st.markdown("**Biggest change in the last year** (relationships that broke or formed)")
                    st.dataframe(pairs.reindex(pairs["shift"].abs().sort_values(ascending=False).index).head(12)
                                 .round(2), hide_index=True, width="stretch")
    with r2:
        b1, b2, b3, b4 = st.columns([2, 2, 1, 1])
        x = b1.selectbox("X", keys, index=keys.index("DGS10") if "DGS10" in keys else 0, format_func=_label,
                         key="ma-px")
        y = b2.selectbox("Y", keys, index=keys.index("^SPX") if "^SPX" in keys else 1, format_func=_label, key="ma-py")
        freq = b3.selectbox("Frequency", list(MA.FREQS), index=1, key="ma-pf")
        yrs = b4.selectbox("Years", [1, 3, 5, 10, 20], index=3, key="ma-pyrs")
        if x != y:
            Fm = MA.frame([x, y], fred, close, freq, yrs).dropna()
            T = MA.transform(Fm, "change", freq).dropna()
            if len(Fm) > 10:
                Z = (Fm - Fm.mean()) / Fm.std()
                _lines(Z.rename(columns={x: MA.INDICATORS[x][0], y: MA.INDICATORS[y][0]}), "z-score", 260, ".1f",
                       title="Both on one scale (each as distance from its average over the range)")
                s1, s2 = st.columns(2)
                with s1:
                    d = T.rename(columns={x: "x", y: "y"}).reset_index(names="date")
                    d["year"] = d["date"].dt.year
                    sc = alt.Chart(d).mark_circle(size=22, opacity=0.6).encode(
                        x=alt.X("x:Q", title=f"{MA.INDICATORS[x][0]} change"),
                        y=alt.Y("y:Q", title=f"{MA.INDICATORS[y][0]} change"),
                        color=alt.Color("year:O", scale=alt.Scale(scheme="viridis"), legend=None),
                        tooltip=["date:T", alt.Tooltip("x:Q", format=".4f"), alt.Tooltip("y:Q", format=".4f")])
                    reg = sc.transform_regression("x", "y").mark_line(color="#f58518")
                    st.altair_chart((sc + reg).properties(height=280, title=f"{freq} changes, corr "
                                                                            f"{T[x].corr(T[y]):+.2f}"), width="stretch")
                with s2:
                    w = {"daily": 63, "weekly": 26, "monthly": 12}[freq]
                    rc = MA.rolling_corr(T[x], T[y], w).rename(f"rolling corr ({w} {freq[:-2] if freq != 'daily' else 'day'}s)")
                    _lines(rc.to_frame(), "corr", 280, ".2f", rule=0.0, title="Is the relationship stable?")
                L = MA.lead_lag(T[x], T[y], {"daily": 20, "weekly": 12, "monthly": 12}[freq])
                L["x leads"] = L["lag"] > 0
                _bars(L.assign(**{"lag (periods)": L["lag"].astype(str)}), "lag (periods)", "corr", 220, fmt="+.2f", sort=list(L["lag"].astype(str)),
                      tooltip=["lag", alt.Tooltip("corr:Q", format="+.2f"), "n"],
                      title=f"Lead / lag: corr of {MA.INDICATORS[x][0]} k periods earlier with "
                            f"{MA.INDICATORS[y][0]} (k > 0: X moves first)")
    with r3:
        c1, c2, c3, c4 = st.columns(4)
        tgt = c1.selectbox("Index", [k for k in ("^SPX", "^NDX", "^RUT", "^KS11", "^N225") if k in keys],
                           format_func=_label, key="ma-pt")
        hh = c2.selectbox("Next", [5, 21, 63, 126], index=1, format_func=lambda v: f"{v} trading days", key="ma-ph")
        how = c3.selectbox("Indicator as", ["z-score", "3-month change"], key="ma-pw",
                           help="z-score: level vs its own 3-year history. 3-month change: its recent move")
        yrs = c4.selectbox("Years", [10, 15, 20, 25], index=1, key="ma-pyr")
        cand = [k for k in keys if k != tgt and k not in ("^SPX", "^NDX", "^RUT")]
        with st.spinner("testing every indicator..."):
            P = _predict(tuple(cand), tgt, hh, how, yrs, _macro_stamp())
        if len(P):
            st.caption("Each indicator as it was known on the day (FRED values only from their publication date) "
                       f"against the index's next {hh} days. t counts one independent observation per {hh} days; "
                       "|t| < 2 is noise. Overlapping windows and many indicators tested: expect a few false hits. "
                       "The Chicago Fed (NFCI) and St. Louis Fed indexes flatter themselves here: their history is "
                       "re-estimated later, so past values already contain some of what followed.")
            show = P.head(30).copy()
            show["label"] = show["key"].map(lambda k: MA.INDICATORS[k][0][:40])
            _bars(show, "label", "corr", max(300, 20 * len(show)), fmt="+.2f", horizontal=True,
                  tooltip=["indicator", alt.Tooltip("corr:Q", format="+.2f"), alt.Tooltip("t:Q", format="+.1f"),
                           alt.Tooltip("top_fifth:Q", format="+.1%"), alt.Tooltip("bottom_fifth:Q", format="+.1%")],
                  title=f"Correlation with the next {hh} days (30 strongest)")
            pk = st.selectbox("Look closer", list(P["key"]), format_func=_label, key="ma-pk")
            Cd = MA.conditional(pk, fred, close, tgt, hh, 5, how, yrs)
            if len(Cd):
                Cd["fifth"] = Cd["bin"].astype(str) + " (" + Cd["from"].round(2).astype(str) + " to " + \
                    Cd["to"].round(2).astype(str) + ")"
                _bars(Cd, "fifth", "mean", 260, fmt="+.1%", sort=list(Cd["fifth"]), highlight="now",
                      tooltip=["fifth", alt.Tooltip("mean:Q", format="+.2%"), alt.Tooltip("median:Q", format="+.2%"),
                               alt.Tooltip("hit:Q", format=".0%"), "n"],
                      title=f"Average next-{hh}-day return of {tgt} by fifth of {MA.INDICATORS[pk][0]} "
                            "(yellow: where it is now)")


@st.cache_data(ttl=1800, show_spinner=False)
def _predict(keys: tuple, tgt: str, h: int, how: str, yrs: int, stamp: str) -> pd.DataFrame:
    fred, close = _macro_data(stamp)
    return MA.predictive(list(keys), fred, close, tgt, h, how, yrs)


# ============================================================================================ volatility & credit stress
ZONE_COLOR = {"stress": "#c62828", "elevated": "#ef6c00", "normal": NEUTRAL, "calm": "#2e7d32"}


def _stress_stamp() -> str:
    st_ = MW.status()
    return _macro_stamp() + "," + ",".join(str(st_.get(p, {}).get("ok_ts", 0)) for p in ("vix_futures", "cftc"))


@st.cache_data(ttl=600, max_entries=4, show_spinner="loading volatility and credit data...")
def _stress_data(stamp: str):
    fred, close = _macro_data(_macro_stamp())
    vx, cf = MW.vix_futures(), MW.cftc()
    P = VS.panel(fred, close, vx, cf)
    G = VS.gauges(P, fred, close, vx, cf) if len(P) else pd.DataFrame()
    vix = close["^VIX"].dropna() if "^VIX" in close else pd.Series(dtype=float)
    spx = close["^SPX"].dropna() if "^SPX" in close else pd.Series(dtype=float)
    return P, G, vix, spx, vx


@st.cache_data(ttl=6 * 3600, max_entries=12, show_spinner="testing every gauge on every day...")
def _stress_lead(day: str, kind: str, size: float, h: int, years: int | None, _P, _vix) -> pd.DataFrame:
    return VS.lead_test(_P, _vix, kind, size, h, years)


def stress_view(H):
    _refresh_line(["live", "macro_market", "vix_futures", "cftc", "fred"], "Volatility and credit data")
    P, G, vix, spx, vx = _stress_data(_stress_stamp())
    if P.empty:
        st.info("Loading data in the background (first time: about a minute). Press Refresh in the sidebar then.")
        return
    t1, t2, t3, t4 = st.tabs(["Now", "VIX futures curve", "Past spikes & crashes", "Did anything move first?"])
    with t1:
        _stress_now(G, vx)
    with t2:
        _stress_curve(vx, vix)
    with t3:
        _stress_events(P, vix, spx)
    with t4:
        _stress_first(P, vix)


def _stress_now(G: pd.DataFrame, vx):
    g = G.set_index("key")
    c = st.columns(5)
    v = g.loc["^VIX"]
    c[0].metric("VIX", f"{v['value']:.2f}", f"{v['d1']:+.2f}", delta_color="inverse")
    if "vx_contango" in g.index:
        x = g.loc["vx_contango"]
        c[1].metric("VIX futures curve", "backwardation" if x["value"] < 0 else "contango",
                    f"{x['value']:+.1f}% 2nd / front", delta_color="off",
                    help="Contango (later months dearer) is the normal state; backwardation (front month dearer) means "
                         "the market pays up for protection right now.")
    if "vix_term" in g.index:
        c[2].metric("VIX / 3-month VIX", f"{g.loc['vix_term', 'value']:.2f}", f"{g.loc['vix_term', 'd1']:+.3f}",
                    delta_color="inverse", help="Above 1: near-term fear exceeds 3-month fear.")
    if "BAMLH0A0HYM2" in g.index:
        c[3].metric("High-yield spread", f"{g.loc['BAMLH0A0HYM2', 'value']:.2f}%",
                    f"{g.loc['BAMLH0A0HYM2', 'd1'] * 100:+.0f}bp", delta_color="inverse")
    elif "hyg_ief" in g.index:
        c[3].metric("HYG / IEF", f"{g.loc['hyg_ief', 'value']:.3f}", f"{g.loc['hyg_ief', 'd1']:+.2%}",
                    help="High-yield bonds against Treasuries. Stands in for the high-yield spread (OAS), which FRED "
                         "has not delivered yet; also moves with interest rates.")
    z = G[G["zone"] != ""]
    hot = z[z["zone"].isin(["elevated", "stress"])]
    c[4].metric("Gauges elevated or worse", f"{len(hot)} of {len(z)}", ", ".join(hot["gauge"].head(2)) or None,
                delta_color="off")
    D = pd.DataFrame({
        "group": G["group"], "gauge": G["gauge"],
        "value": [f"{x:.1f}%" if u == "%" and k in VS.OWN else MA.fmt_value(x, u)
                  for x, u, k in zip(G["value"], G["unit"], G["key"])],
        **{lab: [f"{x:+.1f}%p" if k == "pct_pts" and x == x else MA.fmt_change(x, k, u)
                 for x, k, u in zip(G[col], G["kind"], G["unit"])]
           for col, lab in (("d1", "1 day"), ("w1", "1 week"), ("m1", "1 month"))},
        "stress percentile (10y)": G["stress_pct"], "state": G["zone"],
        "as of": pd.to_datetime(G["as_of"]).dt.strftime("%Y-%m-%d")})
    st.dataframe(D.style.map(lambda x: f"color:{ZONE_COLOR.get(x, NEUTRAL)};font-weight:bold", subset=["state"]),
                 hide_index=True, width="stretch", height=36 * len(D) + 40,
                 column_config={"stress percentile (10y)": st.column_config.ProgressColumn(
                     "stress percentile (10y)", min_value=0, max_value=1, format="percent")})
    miss = [VS.GAUGES[k][0] for k in ("BAMLH0A0HYM2", "BAMLC0A0CM") if k not in g.index]
    st.caption("Stress percentile: share of the last 10 years that was calmer than today (turned round for gauges where "
               "low means stress, such as HYG/IEF or the futures curve). State: calm below 30%, normal, elevated from "
               "80%, stress from 95%. No percentile for gauges whose direction is not clear-cut."
               + (f" Not available until FRED answers: {', '.join(miss)}." if miss else ""))


def _stress_curve(vx, vix: pd.Series):
    if vx is None or not len(vx):
        st.info("VIX futures have not been downloaded yet (first time: under a minute, in the background).")
        return
    last = vx["date"].max()
    pick = st.date_input("Compare with", value=None, min_value=vx["date"].min().date(), max_value=last.date(),
                         key="vs-date", help="Any past day, e.g. 2020-03-16 or 2024-08-05")
    days = {"latest": last, "1 week before": last - pd.Timedelta(days=7), "1 month before": last - pd.Timedelta(days=30)}
    if pick:
        days["chosen day"] = pd.Timestamp(pick)
    rows = []
    for lab, d in days.items():
        C = VS.curve(vx, d)
        if C.empty:
            continue
        d0 = C["date"].iloc[0]
        name = f"{d0:%Y-%m-%d} ({lab})"
        if d0 in vix.index:
            rows.append(dict(day=name, days=0, price=float(vix[d0]), contract="VIX index"))
        rows += [dict(day=name, days=int(a), price=float(b), contract=f"{e:%b %Y}")
                 for a, b, e in zip(C["days"], C["settle"], C["expiry"])]
    R = pd.DataFrame(rows)
    ch = alt.Chart(R).mark_line(point=True).encode(
        x=alt.X("days:Q", title="days to expiry (0 = the VIX itself)"),
        y=alt.Y("price:Q", title="VIX points", scale=alt.Scale(zero=False)),
        color=alt.Color("day:N", scale=alt.Scale(domain=list(dict.fromkeys(R["day"])),
                                                 range=["#f2a900", "#4c78a8", "#9d9d9d", "#c62828"][:R["day"].nunique()]),
                        legend=alt.Legend(orient="bottom", title=None, columns=2, labelLimit=260)),
        tooltip=["day", "contract", "days", alt.Tooltip("price:Q", format=".2f")])
    st.altair_chart(ch.properties(height=420, title="VIX futures curve (settlement prices)"), width="stretch")
    S = VS.vx_series(vx, vix)
    rng = st.segmented_control("Range", ["1y", "3y", "5y", "all"], default="3y", key="vs-rng") or "3y"
    s = S if rng == "all" else S[S.index > S.index[-1] - pd.DateOffset(years=int(rng[:-1]))]
    _lines((s[["contango"]] * 100).rename(columns={"contango": "2nd month vs front month"}), "%", 230, ".1f", rule=0.0,
           title="Contango (above 0) and backwardation (below 0), %")
    back = S["contango"] < 0
    st.caption(f"Backwardation on {back.mean():.0%} of days since {S.index[0]:%Y}; {back.loc[s.index].mean():.0%} in the "
               "range shown. In contango, holding long VIX futures products (UVXY, VXX) loses the difference as each "
               "contract slides down to the VIX. Source: Cboe daily settlements, previous close at the latest.")


def _stress_kind(key: str) -> tuple[str, float, object, object]:
    a, b, c, d = st.columns(4)
    kind = a.selectbox("Move", ["spike", "crash"], format_func={"spike": "VIX spike", "crash": "VIX crash"}.get, key=f"{key}-k")
    opts = [0.25, 0.4, 0.6, 1.0] if kind == "spike" else [0.2, 0.3, 0.4]
    size = b.selectbox("Of at least", opts, index=1, format_func=lambda x: f"{x:{'+' if kind == 'spike' else ''}.0%}"
                       if kind == "spike" else f"-{x:.0%}", key=f"{key}-s-{kind}")
    return kind, size, c, d


def _stress_events(P: pd.DataFrame, vix: pd.Series, spx: pd.Series):
    kind, size, c, d = _stress_kind("vs-ev")
    days = c.selectbox("Within (trading days)", [1, 3, 5, 10], index=2, key="vs-ev-d")
    yrs = d.selectbox("Years", [5, 10, 20, "all"], index=1, key="vs-ev-y")
    v = vix if yrs == "all" else vix[vix.index > vix.index[-1] - pd.DateOffset(years=yrs)]
    ev = VS.add_index(VS.events(v, kind, size, days), spx)
    if ev.empty:
        st.info("No such move in this period. Try a smaller size or more years.")
        return
    base = v.rename("VIX").rename_axis("date").reset_index()
    line = alt.Chart(base).mark_line(strokeWidth=1.2, color="#4c78a8").encode(
        x=alt.X("date:T", title=None), y=alt.Y("VIX:Q", scale=alt.Scale(type="log", zero=False), title="VIX (log scale)"),
        tooltip=["date:T", alt.Tooltip("VIX:Q", format=".2f")]).add_params(_zoom())
    pts = alt.Chart(ev).mark_point(filled=True, size=70, color=DOWN if kind == "spike" else UP).encode(
        x="extreme:T", y="vix_extreme:Q",
        tooltip=["start:T", "extreme:T", alt.Tooltip("vix_start:Q", format=".1f"),
                 alt.Tooltip("vix_extreme:Q", format=".1f"), alt.Tooltip("move:Q", format="+.0%")])
    st.altair_chart((line + pts).properties(height=280, title=f"{len(ev)} VIX {'spikes' if kind == 'spike' else 'crashes'}: "
                                                              f"dots mark the {'peak' if kind == 'spike' else 'low'}"),
                    width="stretch")
    m = st.columns(4)
    m[0].metric("Median move", f"{ev['move'].median():+.0%}")
    m[1].metric(f"Median days to the {'peak' if kind == 'spike' else 'low'}", f"{ev['days_to_extreme'].median():.0f}")
    m[2].metric("S&P 500 during it (median)", f"{ev['spx_during'].median():+.1%}")
    a = ev["spx_after"].dropna()
    allr = (spx.shift(-21) / spx - 1).reindex(v.index).dropna()
    m[3].metric("S&P 500 next 21 days (median)", f"{a.median():+.1%}" if len(a) else "-",
                f"{allr.median():+.1%} on all days", delta_color="off",
                help=f"From the day the move reached the size; {(a > 0).mean():.0%} of {len(a)} were up, against "
                     f"{(allr > 0).mean():.0%} of all days." if len(a) else None)
    T = ev.iloc[::-1]
    st.dataframe(pd.DataFrame({
        "start": T["start"].dt.strftime("%Y-%m-%d"), "reached size": T["trigger"].dt.strftime("%Y-%m-%d"),
        "peak" if kind == "spike" else "low": T["extreme"].dt.strftime("%Y-%m-%d"),
        "VIX from": T["vix_start"].map("{:.1f}".format), "VIX to": T["vix_extreme"].map("{:.1f}".format),
        "move": T["move"].map("{:+.0%}".format), "days": T["days_to_extreme"],
        "S&P during": T["spx_during"].map("{:+.1%}".format),
        "S&P next 21 days": [f"{x:+.1%}" if x == x else "not over yet" for x in T["spx_after"]]}),
        hide_index=True, width="stretch", height=min(36 * len(T) + 40, 330))
    E, n = VS.event_study(ev, P)
    if E.empty:
        st.caption("Too few events to average the gauges around them.")
        return
    st.markdown("**Where the gauges stood around these moves**")
    dflt = [k for k in ("^VIX", "vix_term", "vx_contango", "hyg_ief", "BAMLH0A0HYM2", "^MOVE") if k in E]
    pick = st.multiselect("Gauges", list(E), default=dflt, format_func=lambda k: VS.GAUGES[k][0], key="vs-ev-g")
    if pick:
        L = E[pick].rename(columns={k: f"{VS.GAUGES[k][0]} ({n[k]})" for k in pick}).reset_index().melt(
            "day", var_name="gauge", value_name="z")
        ch = alt.Chart(L).mark_line(strokeWidth=1.8).encode(
            x=alt.X("day:Q", title=f"trading days from the {'low' if kind == 'spike' else 'high'} before the move"),
            y=alt.Y("z:Q", title="stress (z-score, 1 year)"),
            color=alt.Color("gauge:N", legend=alt.Legend(orient="bottom", title=None, columns=2, labelLimit=320)),
            tooltip=["gauge", "day", alt.Tooltip("z:Q", format="+.2f")])
        zero = alt.Chart(pd.DataFrame({"d": [0]})).mark_rule(strokeDash=[4, 4], color=NEUTRAL).encode(x="d:Q")
        st.altair_chart((ch + zero).properties(height=430), width="stretch")
    st.caption("Median over the events (their number in brackets), in standard deviations from the gauge's past-year "
               "average; up = more stress. Day 0 is the VIX's "
               f"{'low' if kind == 'spike' else 'high'} just before the move, which nobody knew at the time, so a dip or "
               "rise into day 0 is partly built in. Whether a gauge really warned is the next tab.")


def _stress_first(P: pd.DataFrame, vix: pd.Series):
    kind, size, c, d = _stress_kind("vs-le")
    h = c.selectbox("Within the next (trading days)", [5, 10, 21], index=1, key="vs-le-h")
    yrs = d.selectbox("Years", ["all", 20, 10], key="vs-le-y")
    L = _stress_lead(f"{P.index[-1]:%Y-%m-%d}|{P.notna().sum().sum()}", kind, size, h, None if yrs == "all" else yrs, P, vix)
    if L.empty:
        st.info("Too few such moves to test. Try a smaller size or a longer window.")
        return
    held = L[L["held_up"]]
    word = "spike" if kind == "spike" else "crash"
    if len(held) > VS.LUCK_MAX:
        b = held.iloc[0]
        st.markdown(f"**{len(held)} of {len(L)} checks held up** for a VIX {word} within {h} days, more than luck gives "
                    f"(up to {VS.LUCK_MAX}). Strongest: **{b['gauge']}** ({b['view']}). When it was in its most-warning "
                    f"fifth, a {word} followed **{b['rate_top']:.0%}** of the time, against {b['base']:.0%} on any day.")
    else:
        st.markdown(f"**No dependable warning** of a VIX {word} within {h} days: {len(held)} of {len(L)} checks held up, "
                    f"and with the dates shuffled, up to {VS.LUCK_MAX} pass by luck.")
    X = L.head(15).copy()
    X["what"] = X["gauge"] + ": " + X["view"]
    X["result"] = np.where(X["held_up"], "held up", "could be luck")
    y = alt.Y("what:N", sort=list(X["what"]), title=None, axis=alt.Axis(labelLimit=330, labelOverlap=False))
    col = alt.Color("result:N", scale=alt.Scale(domain=["held up", "could be luck"], range=["#f2a900", NEUTRAL]),
                    legend=alt.Legend(orient="bottom", title=None))
    tip = ["what", "warns_when", alt.Tooltip("auc:Q", format=".2f"), alt.Tooltip("lo:Q", format=".2f"),
           alt.Tooltip("hi:Q", format=".2f"), "result"]
    b0 = alt.Chart(X)
    ch = (b0.mark_rule(strokeWidth=2).encode(y=y, x=alt.X("lo:Q", title="AUC (0.5 = no information)",
                                                          scale=alt.Scale(domain=[0, 1])), x2="hi:Q", color=col, tooltip=tip)
          + b0.mark_point(filled=True, size=70).encode(y=y, x="auc:Q", color=col, tooltip=tip)
          + alt.Chart(pd.DataFrame({"x": [0.5]})).mark_rule(strokeDash=[4, 4], color=NEUTRAL).encode(x="x:Q"))
    st.altair_chart(ch.properties(height=24 * len(X) + 70, title="15 strongest gauges, with 99% intervals"), width="stretch")
    st.dataframe(pd.DataFrame({
        "gauge": L["gauge"], "looked at": L["view"], "warns when": L["warns_when"], "AUC": L["auc"].round(2),
        "99% interval": [f"{a:.2f} to {b:.2f}" for a, b in zip(L["lo"], L["hi"])],
        "1st / 2nd half": [f"{a:.2f} / {b:.2f}" for a, b in zip(L["first_half"], L["second_half"])],
        f"{word} followed, warning fifth": L["rate_top"].map("{:.1%}".format),
        "on any day": L["base"].map("{:.1%}".format), "warning level now": L["now_pct"],
        "held up": L["held_up"], f"{word} episodes": L["episodes"], "since": pd.to_datetime(L["since"]).dt.strftime("%Y")}),
        hide_index=True, width="stretch", height=420,
        column_config={"warning level now": st.column_config.ProgressColumn(
            "warning level now", min_value=0, max_value=1, format="percent",
            help="Where today sits in the gauge's history, 100% = its strongest warning")})
    st.caption("Every day in history, using only what was known that day: did the gauge tell the days before a VIX "
               f"{word} apart from the rest? AUC: how often it ranks a random day before a {word} above a random other day "
               f"with a similar VIX (above 0.5: high readings warn; below: low ones). The two {word} rates are raw, "
               "without that VIX control. Held up = the 99% interval excludes 0.5 and both halves of history agree; a few "
               "pass by luck even so. The "
               "Chicago Fed and St. Louis Fed indexes are left out: their history is re-estimated later, so their past "
               "values already contain some of what followed.")


# ============================================================================================ breadth & flows
def _metric(col, label, value, delta=None, help=None):
    col.metric(label, value, delta, help=help)


def breadth_tab(H):
    busy = _refresh_line(["live", "daily", "constituents", "cftc"], "Market data")
    auto = st.toggle("Refresh every 2 minutes while this tab is open", True, key="br-auto")
    if MW.daily(with_live=False) is None:
        st.info("Downloading two years of S&P 500 prices in the background (about a minute)..." if busy
                else "No data yet.")
        return

    @st.fragment(run_every=120 if auto else None)
    def _live_parts():
        if auto:
            MW.ensure(["live"])
        b1, b2, b3, b4 = st.tabs(["Breadth", "Volume & sectors", "ETF flows & rotation", "Futures positioning (CFTC)"])
        d = MW.daily()
        cons = MW.constituents()
        mem = [t for t in (cons["ticker"] if cons is not None else d["close"].columns) if t in d["close"].columns]
        br = MW.breadth(d["close"][mem], d["volume"][mem], d["high"][mem], d["low"][mem])
        snap = MW.snapshot(d, cons)
        pace = snap.attrs.get("pace", 1.0)
        last = br.index[-1]
        open_, _ = MW.us_session()
        with b1:
            st.caption(f"S&P 500 members ({len(mem)}), {'live: ' if open_ and pace < 1 else ''}{last:%Y-%m-%d}"
                       + (f", {pace:.0%} of the session done" if pace < 1 else "") + ".")
            L, P_ = br.iloc[-1], br.iloc[-2]
            dvr = L["dollar_volume_vs_20d"] / pace
            m = st.columns(4)
            _metric(m[0], "Stocks up today", f"{L['pct_up']:.0%}", f"{int(L['advancers'])} up / {int(L['decliners'])} down",
                    "advancers among the S&P 500 members")
            _metric(m[1], "Volume in rising stocks", f"{L['up_volume_share']:.0%}",
                    f"{L['up_volume_share'] - P_['up_volume_share']:+.0%} vs yesterday",
                    "share of today's share volume traded in stocks that are up; > 80% or < 20% are strong days")
            _metric(m[2], "Dollar volume vs 20-day avg", f"{dvr:.2f}x",
                    help="today's traded value (scaled to a full session while it runs) vs the 20-day average")
            _metric(m[3], "New 52-week highs / lows", f"{int(L['new_highs'])} / {int(L['new_lows'])}")
            m = st.columns(4)
            _metric(m[0], "Above 50-day average", f"{L['above_50d']:.0%}", f"{L['above_50d'] - br['above_50d'].iloc[-6]:+.0%} in a week")
            _metric(m[1], "Above 200-day average", f"{L['above_200d']:.0%}", f"{L['above_200d'] - br['above_200d'].iloc[-22]:+.0%} in a month")
            _metric(m[2], "McClellan oscillator", f"{L['mcclellan']:+.0f}", f"{L['mcclellan'] - P_['mcclellan']:+.0f}",
                    "momentum of net advances (19 vs 39-day EMA); above 0 = broadening, below = narrowing")
            cc = MW.concentration(snap)
            if cc:
                _metric(m[3], "Index vs equal weight today", f"{cc['index_move']:+.2%} / {cc['eq_weight']:+.2%}",
                        f"top 10 stocks: {cc['top_move']:+.2%} of it",
                        f"cap-weighted move (State Street weights) vs the average stock; the 10 largest "
                        f"({', '.join(cc['top'])}) are {cc['top_weight']:.0%} of the index")
            per = st.segmented_control("Period", ["3m", "6m", "1y", "2y"], default="1y", key="br-per")
            n = {"3m": 63, "6m": 126, "1y": 252, "2y": 600}[per or "1y"]
            B = br.iloc[-n:]
            spy = d["close"]["SPY"].reindex(B.index) if "SPY" in d["close"] else None
            g1, g2 = st.columns(2)
            with g1:
                if spy is not None:
                    _lines((spy / spy.iloc[0]).rename("SPY (growth of $1)").to_frame(), "SPY", 200, ".2f",
                           title="S&P 500 (SPY)")
                _lines(B[["above_20d", "above_50d", "above_200d"]].rename(columns=lambda c: c.replace("above_", "above ")
                                                                           .replace("d", "-day avg")),
                       "share of stocks", 240, ".0%", title="Share of members above their moving averages")
            with g2:
                _lines(B[["ad_line"]].rename(columns={"ad_line": "advance-decline line"}), "cumulative", 200, ",.0f",
                       title="Advance-decline line (rising with the index = healthy breadth)")
                _lines(B[["mcclellan"]], "oscillator", 240, "+.0f", rule=0.0, title="McClellan oscillator")
            hl = B[["new_highs", "new_lows"]].copy()
            hl["new_lows"] = -hl["new_lows"]
            hl = hl.reset_index(names="date").melt("date", var_name="side", value_name="stocks")
            ch = alt.Chart(hl).mark_bar().encode(x=alt.X("date:T", title=None), y=alt.Y("stocks:Q", title="stocks"),
                                                 color=alt.Color("side:N", scale=alt.Scale(range=[UP, DOWN]),
                                                                 legend=alt.Legend(orient="bottom", title=None)),
                                                 tooltip=["date:T", "side:N", "stocks:Q"])
            st.altair_chart(ch.properties(height=200, title="New 52-week highs (up) and lows (down)"), width="stretch")
            dv = B[["dollar_volume_vs_20d"]].copy()
            if pace < 1:
                dv.iloc[-1] = dv.iloc[-1] / pace
            _lines(dv.rename(columns={"dollar_volume_vs_20d": "dollar volume / 20-day avg"}), "x", 200, ".2f",
                   rule=1.0, title="Market dollar volume vs its 20-day average (spikes: capitulation or big news)")
        with b2:
            S = MW.sectors(snap)
            if len(S):
                st.markdown("**Sectors today** (S&P 500 members by GICS sector, from the sector SPDRs)")
                st.dataframe(S.style.format({"median_change": "{:+.2%}", "pct_up": "{:.0%}", "above_50d": "{:.0%}",
                                             "above_200d": "{:.0%}", "rel_volume": "{:.2f}x", "weight": "{:.1%}",
                                             "contribution": "{:+.2%}", "chg_1m": "{:+.1%}"})
                             .map(lambda v: f"color:{UP}" if isinstance(v, float) and v > 0 else
                                  f"color:{DOWN}" if isinstance(v, float) and v < 0 else "",
                                  subset=["median_change", "contribution", "chg_1m"]),
                             hide_index=True, width="stretch", height=36 * len(S) + 40)
                _bars(S, "sector", "contribution", 300, fmt="+.2%", horizontal=True,
                      title="Contribution to the S&P 500's move today (weight x change)")
            st.markdown("**Movers**")
            st.caption("Relative volume: today's volume vs its 20-day average"
                       + (", scaled to a full session." if pace < 1 else "."))
            cols = ["ticker", "name", "sector", "change", "rel_volume", "dollar_volume_m", "chg_1m", "off_52w_high"]
            fm = {"change": "{:+.2%}", "rel_volume": "{:.2f}x", "dollar_volume_m": "${:,.0f}M", "chg_1m": "{:+.1%}",
                  "off_52w_high": "{:+.1%}"}
            cols = [c for c in cols if c in snap]
            q1, q2 = st.columns(2)
            with q1:
                st.caption("Biggest gainers")
                H.table(snap.nlargest(15, "change")[cols], fm, height=330, filter_box=False)
                st.caption("Unusual volume (at least $50M traded)")
                H.table(snap[snap["dollar_volume_m"] >= 50].nlargest(15, "rel_volume")[cols], fm, height=330,
                        filter_box=False)
            with q2:
                st.caption("Biggest losers")
                H.table(snap.nsmallest(15, "change")[cols], fm, height=330, filter_box=False)
                st.caption("Most traded (dollar volume)")
                H.table(snap.nlargest(15, "dollar_volume_m")[cols], fm, height=330, filter_box=False)
        with b3:
            Fl = MW.flows(d)
            st.caption("Money-flow proxies (true ETF creations/redemptions and investor-type flows are not free): "
                       "net flow = dollar volume on up days minus down days, in days of average volume (5 days, and "
                       "per day over 20); CMF = Chaikin money flow (closes near the day's high on volume, -1..1); "
                       "relative volume = today vs 20-day average" + (" (scaled to a full session)" if pace < 1 else "")
                       + "; RS 1m = return vs SPY over a month.")
            grp = st.pills("Groups", list(MW.FLOW_ETFS), selection_mode="multi", default=list(MW.FLOW_ETFS),
                           key="br-fg")
            Fv = Fl[Fl["group"].isin(grp or list(MW.FLOW_ETFS))]
            Fv = Fv.assign(_o=Fv["group"].map({g: i for i, g in enumerate(MW.FLOW_ETFS)})) \
                .sort_values(["_o", "dollar_volume_m"], ascending=[True, False]).drop(columns="_o")
            H.table(Fv, {"change": "{:+.2%}", "chg_1w": "{:+.1%}", "chg_1m": "{:+.1%}", "dollar_volume_m": "${:,.0f}M",
                         "rel_volume": "{:.2f}x", "net_flow_5d": "{:+.2f}", "net_flow_20d": "{:+.2f}",
                         "cmf20": "{:+.2f}", "rs_1m": "{:+.1%}"}, height=430)
            _bars(Fv.sort_values("net_flow_5d"), "ticker", "net_flow_5d", 360, fmt="+.1f", sort="-y",
                  tooltip=["ticker", "group", alt.Tooltip("net_flow_5d:Q", format="+.2f"),
                           alt.Tooltip("chg_1w:Q", format="+.1%")],
                  title="Net flow proxy, last 5 days (days of average dollar volume)")
            r_1, r_2 = st.columns(2)
            with r_1:
                R = MW.rotation(d["close"])
                if len(R):
                    base = alt.Chart(R)
                    lines = base.mark_line(opacity=0.5).encode(x=alt.X("ratio:Q", scale=alt.Scale(zero=False),
                                                                        title="RS ratio (strength vs SPY)"),
                                                               y=alt.Y("momentum:Q", scale=alt.Scale(zero=False),
                                                                       title="RS momentum"),
                                                               color=alt.Color("ticker:N", legend=None), order="step:Q",
                                                               detail="ticker:N")
                    pts = base.mark_circle().encode(x="ratio:Q", y="momentum:Q", color=alt.Color("ticker:N", legend=None),
                                                    size=alt.condition(alt.datum.last, alt.value(110), alt.value(18)),
                                                    tooltip=["ticker", "name", "date:T",
                                                             alt.Tooltip("ratio:Q", format=".1f"),
                                                             alt.Tooltip("momentum:Q", format=".1f")])
                    lab = base.transform_filter(alt.datum.last).mark_text(dx=14, fontSize=11).encode(
                        x="ratio:Q", y="momentum:Q", text="ticker:N", color=alt.Color("ticker:N", legend=None))
                    rules = alt.Chart(pd.DataFrame({"v": [100]}))
                    st.altair_chart((rules.mark_rule(color=NEUTRAL).encode(x="v:Q") +
                                     rules.mark_rule(color=NEUTRAL).encode(y="v:Q") + lines + pts + lab)
                                    .properties(height=380, title="Sector rotation vs SPY (last 6 weeks)"),
                                    width="stretch")
                    st.caption("Top right: leading. Bottom right: weakening. Bottom left: lagging. Top left: "
                               "improving. Sectors usually rotate clockwise.")
            with r_2:
                LS = MW.leverage_sentiment(d)
                if len(LS.columns):
                    sm = LS.rolling(5, min_periods=1).mean().iloc[-n:]
                    _lines(sm, "bull share", 380, ".0%", rule=0.5,
                           title="Leveraged bull vs bear ETF dollar volume (5-day average)")
                    st.caption("Share of the pair's traded dollars in the 3x bull fund. Retail-heavy: very high "
                               "readings have tended to come near short-term tops, very low near bottoms.")
        with b4:
            Cf = MW.cftc()
            if Cf is None or not len(Cf):
                st.info("CFTC data not loaded yet.")
            else:
                Pz = MW.positioning(Cf)
                st.caption(f"CFTC Traders in Financial Futures, positions of {Pz['date'].max():%Y-%m-%d} (Tuesday; "
                           "published Friday). Net = long minus short contracts, as a share of open interest. Asset "
                           "managers: pension and mutual funds (slow money). Leveraged funds: hedge funds and CTAs "
                           "(fast money). Dealers: banks, usually the other side. z (3y): vs the last 3 years.")
                H.table(Pz.drop(columns=["code"]).assign(date=Pz["date"].dt.strftime("%Y-%m-%d")),
                        {"net_pct_oi": "{:+.1%}", "chg_1w": "{:+.1%}", "chg_4w": "{:+.1%}", "z3y": "{:+.1f}",
                         "pct_since_2010": "{:.0%}", "net_contracts": "{:+,.0f}"}, height=420)
                mk = st.selectbox("History of", list(MW.CFTC_MARKETS), format_func=lambda c: MW.CFTC_MARKETS[c],
                                  key="br-cftc-m")
                Hh = MW.positioning_history(Cf, mk)
                yrs = st.segmented_control("Years", ["2", "5", "10", "all"], default="5", key="br-cftc-y")
                if yrs and yrs != "all":
                    Hh = Hh[Hh.index > Hh.index[-1] - pd.DateOffset(years=int(yrs))]
                _lines(Hh, "net, share of open interest", 320, "+.0%", rule=0.0,
                       title=f"{MW.CFTC_MARKETS[mk]}: net positioning by trader group")

    _live_parts()

