"""Ticker helpers for the dashboard (no Streamlit here, so it can be tested).

* names() / name_of(t): full company or fund names from the Nasdaq Trader symbol directory (every US-listed stock
  and ETF; free, no key; cached for a week in <data folder>/.cache/symbols.csv), with SEC names as a fallback.
* tv_symbol(t) / tv_url(t): TradingView symbol (exchange prefix) and chart link; yahoo_url, sec_url.
* html_table(df): a sortable, filterable HTML table whose ticker cells link to TradingView and show the full
  name on hover (st.dataframe cannot show per-cell hover text).
* tv_widget(t): TradingView's free embeddable chart for the dashboard.
"""
from __future__ import annotations

import hashlib
import html
import io
import json
import math
import re
import time
from functools import lru_cache
from pathlib import Path

import pandas as pd

from ..config import CACHE_DIR

LISTS = {"nasdaq": "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt",
         "other": "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt"}
# otherlisted.txt exchange codes -> TradingView prefixes (NYSE American and NYSE Arca are "AMEX" on TradingView)
TV_EXCHANGE = {"Q": "NASDAQ", "N": "NYSE", "A": "AMEX", "P": "AMEX", "Z": "CBOE", "V": "IEX"}
INDEX_TV = {"^VIX": "TVC:VIX", "^GSPC": "SP:SPX", "^NDX": "NASDAQ:NDX", "^IXIC": "NASDAQ:IXIC", "^DJI": "DJ:DJI",
            "^TNX": "TVC:TNX", "^IRX": "TVC:IRX", "^RUT": "TVC:RUT", "^VIX3M": "CBOE:VIX3M", "DX-Y.NYB": "TVC:DXY",
            "BTC-USD": "BITSTAMP:BTCUSD", "ETH-USD": "BITSTAMP:ETHUSD"}
_SUFFIX = re.compile(r"\s*[-,]?\s*(common stock|common shares|ordinary shares|class [a-c] (common stock|ordinary "
                     r"shares|shares)|american depositary shares?|depositary shares?|shares of beneficial interest|"
                     r"units?)\b.*$", re.I)


def clean_name(name: str) -> str:
    """'Apple Inc. - Common Stock' -> 'Apple Inc.'; ETF names are kept whole."""
    n = str(name or "").strip()
    if " ETF" in n or " Fund" in n or "Trust" in n and "ETF" in n:
        return n
    out = _SUFFIX.sub("", n).strip(" -,")
    return out or n


def _download() -> pd.DataFrame:
    import requests
    rows = []
    for name, url in LISTS.items():
        txt = requests.get(url, timeout=30).text
        df = pd.read_csv(io.StringIO(txt), sep="|", dtype=str).iloc[:-1]          # last line is a timestamp
        sym = df["Symbol"] if name == "nasdaq" else df["ACT Symbol"]
        ex = pd.Series("Q", index=df.index) if name == "nasdaq" else df["Exchange"]
        rows.append(pd.DataFrame({"symbol": sym, "name": df["Security Name"], "exchange": ex, "etf": df["ETF"],
                                  "test": df["Test Issue"]}))
    u = pd.concat(rows, ignore_index=True).dropna(subset=["symbol"])
    u = u[u["test"] != "Y"].drop(columns="test")
    u["ticker"] = u["symbol"].str.replace(".", "-", regex=False)                  # Yahoo style: BRK-B
    return u.drop_duplicates("ticker")


def directory(max_age_days: float = 7.0, cache: Path | None = None) -> pd.DataFrame:
    """ticker, name, exchange code, etf flag for every US-listed security (cached; stale copy if offline)."""
    p = cache or (CACHE_DIR / "symbols.csv")
    fresh = p.exists() and time.time() - p.stat().st_mtime < max_age_days * 86400
    if not fresh:
        try:
            d = _download()
            p.parent.mkdir(parents=True, exist_ok=True)
            d.to_csv(p, index=False)
        except Exception:
            pass
    if p.exists():
        return pd.read_csv(p, dtype=str, keep_default_na=False)
    return pd.DataFrame(columns=["symbol", "name", "exchange", "etf", "ticker"])


@lru_cache(maxsize=1)
def _maps() -> tuple[dict, dict]:
    d = directory()
    names = {t: clean_name(n) for t, n in zip(d["ticker"], d["name"])}
    ex = dict(zip(d["ticker"], d["exchange"]))
    try:                                            # SEC names for anything the directory lacks
        from ..research import stock_data as SD
        s = SD.DATA / "sec" / "tickers.csv"
        if s.exists():
            t = pd.read_csv(s)
            col = "yahoo" if "yahoo" in t else "ticker"
            for k, n in zip(t[col], t["name"] if "name" in t else t.get("title", [])):
                names.setdefault(str(k), str(n).title() if str(n).isupper() else str(n))
    except Exception:
        pass
    return names, ex


def names() -> dict:
    return _maps()[0]


def name_of(t: str) -> str:
    return names().get(str(t).upper(), "")


def resolve(text: str, names_map: dict | None = None) -> str:
    """What the user typed -> a ticker: an exact ticker wins, else the company whose name starts with the text
    (shortest name first, so 'nvidia' -> NVDA, 'apple' -> AAPL), else the text itself as a ticker."""
    q = str(text or "").strip().lstrip("/").strip()
    if not q:
        return ""
    nm = names_map if names_map is not None else names()
    up = q.upper().replace(".", "-") if q.upper() not in nm else q.upper()
    if up in nm:
        return up
    low = q.lower()
    hits = [(len(n), t) for t, n in nm.items() if n and n.lower().startswith(low)]
    if not hits:
        words = [(len(n), t) for t, n in nm.items() if n and f" {low}" in f" {n.lower()}"]
        hits = words
    if hits:
        return sorted(hits)[0][1]
    return q.upper() if re.fullmatch(r"\^?[A-Za-z0-9][A-Za-z0-9.\-=]{0,9}", q) else ""   # unknown, ticker-like


# Yahoo suffix of non-US listings (held by ETFs) -> TradingView exchange
SUFFIX_TV = {"TO": "TSX", "V": "TSXV", "L": "LSE", "T": "TSE", "HK": "HKEX", "TW": "TWSE", "KS": "KRX", "KQ": "KRX",
             "AX": "ASX", "DE": "XETR", "PA": "EURONEXT", "AS": "EURONEXT", "BR": "EURONEXT", "MI": "MIL",
             "SW": "SIX", "MC": "BME", "ST": "OMXSTO", "CO": "OMXCOP", "HE": "OMXHEX", "OL": "OSL", "SS": "SSE",
             "SZ": "SZSE", "NS": "NSE", "BO": "BSE", "JO": "JSE", "SA": "BMFBOVESPA", "MX": "BMV"}


def tv_symbol(t: str) -> str:
    t = str(t).upper().strip()
    if t in INDEX_TV:
        return INDEX_TV[t]
    m = re.fullmatch(r"([A-Z0-9\-]+)\.([A-Z]{1,2})", t)
    if m and m.group(2) in SUFFIX_TV:
        base = m.group(1).lstrip("0") if m.group(2) == "HK" else m.group(1)
        return f"{SUFFIX_TV[m.group(2)]}:{base.replace('-', '.')}"
    base = t.replace("-", ".")
    ex = TV_EXCHANGE.get(_maps()[1].get(t, ""), "")
    return f"{ex}:{base}" if ex else base


def tv_url(t: str) -> str:
    return "https://www.tradingview.com/chart/?symbol=" + tv_symbol(t).replace(":", "%3A")


def yahoo_url(t: str) -> str:
    return f"https://finance.yahoo.com/quote/{str(t).upper()}"


def sec_url(cik) -> str:
    return f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={int(cik):010d}&type=&dateb=&owner=include"


def tv_widget(t: str, theme: str = "dark", height: int = 520, interval: str = "D") -> str:
    """HTML of TradingView's embeddable advanced chart (free; loads from s3.tradingview.com)."""
    cfg = {"autosize": True, "symbol": tv_symbol(t), "interval": interval, "timezone": "America/New_York",
           "theme": theme, "style": "1", "locale": "en", "allow_symbol_change": True, "hide_side_toolbar": False,
           "studies": ["STD;SMA"], "support_host": "https://www.tradingview.com"}
    return (f'<style>html,body{{height:{height}px;margin:0}}</style>'
            f'<div class="tradingview-widget-container" style="height:{height}px;width:100%">'
            f'<div class="tradingview-widget-container__widget" style="height:{height - 30}px;width:100%"></div>'
            '<script type="text/javascript" src="https://s3.tradingview.com/external-embedding/'
            f'embed-widget-advanced-chart.js" async>{json.dumps(cfg)}</script></div>')


# --------------------------------------------------------------------------------------------- HTML table
def _fmt(v, f) -> str:
    if v is None or (isinstance(v, float) and math.isnan(v)) or (not isinstance(v, (list, dict)) and pd.isna(v)):
        return "-"
    if f:
        try:
            return f(v) if callable(f) else f.format(v)
        except (ValueError, TypeError):
            return str(v)
    if isinstance(v, float):
        return f"{v:,.4g}"
    return str(v)


def ticker_cell(t: str, link_lookup: bool = True) -> str:
    t = str(t)
    nm = name_of(t)
    tip = html.escape((nm + " | " if nm else "") + "open the chart on TradingView")
    s = (f'<a class="qtk" href="{html.escape(tv_url(t))}" target="_blank" rel="noopener" title="{tip}">'
         f'{html.escape(t)}</a>')
    if link_lookup:
        s += (f' <a class="qlk qts-look" href="#" data-t="{html.escape(t)}" title="chart, ranks and reasons for '
              f'{html.escape(t)} (opens over this page)">&#128269;</a>')
    return s


def html_table(df: pd.DataFrame, fmt: dict | None = None, ticker_cols=("ticker", "symbol"), height: int = 520,
               filter_box: bool = True, link_lookup: bool = True, wrap_cols=("why", "signals", "reasons", "flags",
               "red flags", "AI summary", "note", "meaning")) -> str:
    """Sortable (click a header), filterable HTML table. Ticker cells link to TradingView with the full name on
    hover, plus a magnifier that opens the ticker in this dashboard (a popup, without reloading the page)."""
    fmt = fmt or {}
    head = "".join(f'<th data-c="{i}">{html.escape(str(c))}</th>' for i, c in enumerate(df.columns))
    body = []
    for row in df.itertuples(index=False):
        cells = []
        for c, v in zip(df.columns, row):
            if c in ticker_cols and isinstance(v, str) and v:
                cells.append(f'<td data-v="{html.escape(v)}">{ticker_cell(v, link_lookup)}</td>')
                continue
            num = isinstance(v, (int, float)) and not isinstance(v, bool) and not (isinstance(v, float) and
                                                                                   math.isnan(v))
            sv = f' data-v="{float(v)!r}"' if num else ""
            cls = ' class="w"' if c in wrap_cols else (' class="n"' if num else "")
            txt = _fmt(v, fmt.get(c))
            if isinstance(v, str) and v.startswith(("http://", "https://")):
                txt = f'<a href="{html.escape(v)}" target="_blank" rel="noopener">link</a>'
            else:
                txt = html.escape(txt)
            cells.append(f"<td{cls}{sv}>{txt}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    tid = "q" + hashlib.md5((head + "".join(body) + str(height)).encode()).hexdigest()[:10]  # same table, same html
    filt = (f'<input class="qf" id="{tid}f" placeholder="filter rows (ticker, name, reason...)">'
            if filter_box else "")
    return f"""
<style>
.qw{{max-height:{height}px;overflow:auto;border:1px solid rgba(128,128,128,.3);border-radius:6px;font-size:13px}}
.qw table{{border-collapse:collapse;width:100%}}
.qw th{{position:sticky;top:0;background:rgba(128,128,128,.18);backdrop-filter:blur(6px);cursor:pointer;
  text-align:left;padding:4px 8px;white-space:nowrap;font-weight:600}}
.qw td{{padding:3px 8px;border-top:1px solid rgba(128,128,128,.15);white-space:nowrap}}
.qw td.n{{text-align:right;font-variant-numeric:tabular-nums}}
.qw td.w{{white-space:normal;min-width:260px;max-width:560px}}
.qw tr:hover td{{background:rgba(76,155,232,.10)}}
.qw a.qtk{{font-weight:600;text-decoration:none}} .qw a.qlk{{text-decoration:none;font-size:11px;opacity:.6}}
.qf{{margin:0 0 6px 0;padding:4px 8px;width:320px;border-radius:6px;border:1px solid rgba(128,128,128,.4);
  background:transparent;color:inherit}}
</style>
{filt}<div class="qw"><table id="{tid}"><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table></div>
<script>
(function(){{
  var tb = document.getElementById('{tid}');
  if (!tb) return;
  var fi = document.getElementById('{tid}f');
  if (fi) fi.addEventListener('input', function(){{
    var q = fi.value.toLowerCase();
    Array.from(tb.tBodies[0].rows).forEach(function(r){{
      var t = r.textContent.toLowerCase() + ' ' + Array.from(r.querySelectorAll('a.qtk')).map(function(a){{
        return a.title.toLowerCase();}}).join(' ');
      r.style.display = t.indexOf(q) >= 0 ? '' : 'none';
    }});
  }});
  tb.querySelectorAll('th').forEach(function(th){{
    th.addEventListener('click', function(){{
      var c = +th.dataset.c, asc = th.dataset.asc !== '1';
      tb.querySelectorAll('th').forEach(function(h){{ h.dataset.asc = ''; h.innerText = h.innerText.replace(/ [\\u25B2\\u25BC]$/, ''); }});
      th.dataset.asc = asc ? '1' : '0'; th.innerText += asc ? ' \\u25B2' : ' \\u25BC';
      var rows = Array.from(tb.tBodies[0].rows);
      rows.sort(function(a, b){{
        var x = a.cells[c].dataset.v, y = b.cells[c].dataset.v;
        x = x === undefined ? a.cells[c].innerText : x; y = y === undefined ? b.cells[c].innerText : y;
        var nx = parseFloat(x), ny = parseFloat(y), r;
        if (!isNaN(nx) && !isNaN(ny)) r = nx - ny;
        else if (x === '-' || x === '') r = 1; else if (y === '-' || y === '') r = -1;
        else r = String(x).localeCompare(String(y));
        return asc ? r : -r;
      }});
      rows.forEach(function(r){{ tb.tBodies[0].appendChild(r); }});
    }});
  }});
}})();
</script>"""
