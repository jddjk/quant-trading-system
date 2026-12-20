"""Treemap heatmaps for the dashboard (no Streamlit here, so it can be tested).

treemap(df, group, size, color): squarified treemap rectangles (groups first, then the items inside each group),
drawn with Altair by chart(). tv_heatmap(): TradingView's free live market heatmap widget.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd


def _worst(row: list[float], w: float) -> float:
    s = sum(row)
    return max(max(w * w * r / (s * s), (s * s) / (w * w * r)) for r in row) if s > 0 and w > 0 else float("inf")


def squarify(sizes: list[float], x: float, y: float, w: float, h: float) -> list[tuple[float, float, float, float]]:
    """Rectangles (x0, y0, x1, y1) with areas proportional to `sizes` (sorted descending gives the best shapes)."""
    total = float(sum(sizes))
    if total <= 0 or not sizes:
        return [(x, y, x, y)] * len(sizes)
    areas = [s * w * h / total for s in sizes]
    out: list = []
    i = 0
    while i < len(areas):
        short = min(w, h)
        row = [areas[i]]
        j = i + 1
        while j < len(areas) and _worst(row + [areas[j]], short) <= _worst(row, short):
            row.append(areas[j])
            j += 1
        s = sum(row)
        if w >= h:                                   # lay the row along the left edge
            cw = s / h if h else 0
            yy = y
            for a in row:
                hh = a / cw if cw else 0
                out.append((x, yy, x + cw, yy + hh))
                yy += hh
            x, w = x + cw, w - cw
        else:                                        # along the top edge
            ch = s / w if w else 0
            xx = x
            for a in row:
                ww = a / ch if ch else 0
                out.append((xx, y, xx + ww, y + ch))
                xx += ww
            y, h = y + ch, h - ch
        i = j
    return out


def treemap(df: pd.DataFrame, group: str, size: str, width: float = 100.0, height: float = 60.0,
            pad: float = 0.35) -> pd.DataFrame:
    """df plus x0, y0, x1, y1 (and the group frame) for a two-level treemap."""
    d = df[df[size].fillna(0) > 0].copy()
    g = d.groupby(group)[size].sum().sort_values(ascending=False)
    frames = dict(zip(g.index, squarify(list(g.values), 0, 0, width, height)))
    parts = []
    for name, (gx0, gy0, gx1, gy1) in frames.items():
        sub = d[d[group] == name].sort_values(size, ascending=False)
        rects = squarify(list(sub[size].values), gx0 + pad, gy0 + pad * 3,
                         max(gx1 - gx0 - 2 * pad, 0), max(gy1 - gy0 - 4 * pad, 0))
        sub[["x0", "y0", "x1", "y1"]] = np.array(rects) if len(rects) else np.empty((0, 4))
        sub[["gx0", "gy0", "gx1", "gy1"]] = (gx0, gy0, gx1, gy1)
        parts.append(sub)
    return pd.concat(parts) if parts else d.assign(x0=[], y0=[], x1=[], y1=[])


def chart(t: pd.DataFrame, color: str, label: str = "ticker", group: str = "group", tooltip: list | None = None,
          scheme: str = "redyellowgreen", domain: tuple | None = None, height: int = 620, fmt: str = "+.1%"):
    import altair as alt
    t = t.copy()
    t["_area"] = (t["x1"] - t["x0"]) * (t["y1"] - t["y0"])
    t["_cx"], t["_cy"] = (t["x0"] + t["x1"]) / 2, (t["y0"] + t["y1"]) / 2
    sx = alt.Scale(domain=[0, float(t["x1"].max() if len(t) else 1)], nice=False, zero=True)
    sy = alt.Scale(domain=[0, float(t["y1"].max() if len(t) else 1)], nice=False, zero=True, reverse=True)
    none = alt.Axis(labels=False, ticks=False, grid=False, domain=False, title=None)
    sc = alt.Scale(scheme=scheme, domain=list(domain), clamp=True) if domain else alt.Scale(scheme=scheme)
    tips = tooltip or [label, group, alt.Tooltip(f"{color}:Q", format=fmt)]
    rect = alt.Chart(t).mark_rect(stroke="#111", strokeWidth=0.6).encode(
        x=alt.X("x0:Q", scale=sx, axis=none), x2="x1", y=alt.Y("y0:Q", scale=sy, axis=none), y2="y1",
        color=alt.Color(f"{color}:Q", scale=sc, legend=alt.Legend(orient="bottom", format=fmt, title=None)),
        tooltip=tips)
    lab = t[label].astype(str).str.len()
    big = t[((t["x1"] - t["x0"]) >= 0.75 * lab + 0.6) & ((t["y1"] - t["y0"]) >= 1.6)]   # labels that fit
    text = alt.Chart(big).mark_text(fontSize=11, fontWeight="bold", color="#111").encode(
        x=alt.X("_cx:Q", scale=sx), y=alt.Y("_cy:Q", scale=sy), text=f"{label}:N", tooltip=tips)
    g = t.drop_duplicates(group)
    gl = alt.Chart(g).mark_text(align="left", baseline="top", dx=3, dy=1, fontSize=11, color="#ddd").encode(
        x=alt.X("gx0:Q", scale=sx), y=alt.Y("gy0:Q", scale=sy), text=f"{group}:N")
    return (rect + text + gl).properties(height=height).configure_view(strokeWidth=0)


SOURCES = {"S&P 500": "SPX500", "Nasdaq-100": "NASDAQ100", "Dow Jones 30": "DJDJI", "All US stocks": "AllUSA"}
PERIODS = {"1 day": "change", "1 week": "Perf.W", "1 month": "Perf.1M", "3 months": "Perf.3M",
           "year to date": "Perf.YTD", "1 year": "Perf.Y"}


def tv_heatmap(source: str = "SPX500", color: str = "change", theme: str = "dark", height: int = 640) -> str:
    """TradingView's live stock heatmap (sectors, sized by market cap); free embed from s3.tradingview.com."""
    cfg = {"exchanges": [], "dataSource": source, "grouping": "sector", "blockSize": "market_cap_basic",
           "blockColor": color, "locale": "en", "symbolUrl": "", "colorTheme": theme, "hasTopBar": True,
           "isDataSetEnabled": True, "isZoomEnabled": True, "hasSymbolTooltip": True, "isMonoSize": False,
           "width": "100%", "height": "100%"}
    return (f'<style>html,body{{height:{height}px;margin:0}}</style>'
            f'<div class="tradingview-widget-container" style="height:{height}px;width:100%">'
            '<div class="tradingview-widget-container__widget" style="height:100%;width:100%"></div>'
            '<script type="text/javascript" src="https://s3.tradingview.com/external-embedding/'
            f'embed-widget-stock-heatmap.js" async>{json.dumps(cfg)}</script></div>')
