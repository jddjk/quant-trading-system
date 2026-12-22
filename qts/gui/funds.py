"""ETF / ETN / leveraged-product look-through for the dashboard (no Streamlit here, so it can be tested).

* classify(t): is it a fund, which wrapper (ETF / ETN), its daily leverage and the underlying it follows. Comes from
  the leveraged-product catalog (qts.letf_screen.catalog), a small table of single-stock / crypto / volatility
  products below, and the fund's name (e.g. "GraniteShares 2x Long NVDA Daily ETF" -> 2x NVDA). No network.
* holdings(t): what a fund holds. SPDR funds (SPY, DIA, XLK, XBI, ...): the issuer's full daily holdings file from
  State Street, with weights. Others: Yahoo's top 10 holdings plus sector and asset mix. Cached for a day in
  <data folder>/.cache/funds; a stale copy is used when offline.
* look_through(t): classify + holdings, and for a leveraged, inverse, swap-based or note product the holdings of the
  underlying it tracks (SOXL -> SOXX's holdings, TQQQ -> QQQ's), each with its exposure per $1 of the product.
"""
from __future__ import annotations

import io
import json
import re
import time
from pathlib import Path

import pandas as pd

from ..config import CACHE_DIR

CACHE = CACHE_DIR / "funds"
TTL = 24 * 3600
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
SSGA_URL = ("https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/"
            "holdings-daily-us-en-{t}.xlsx")
# SPDR funds whose full holdings State Street publishes daily (others are tried when the name says SPDR)
SSGA = {"SPY", "SPLG", "DIA", "MDY", "XLK", "XLF", "XLE", "XLV", "XLI", "XLU", "XLB", "XLP", "XLY", "XLC", "XLRE",
        "XBI", "XME", "XOP", "XRT", "XHB", "XSD", "KRE", "KBE", "XAR", "XPH", "XTN", "SPYG", "SPYV", "RSP"}

# product -> (underlying, daily leverage, what it is); for products the leveraged catalog does not cover
SPECIAL: dict[str, tuple[str, float, str]] = {
    "IBIT": ("BTC-USD", 1, "spot bitcoin"), "FBTC": ("BTC-USD", 1, "spot bitcoin"),
    "GBTC": ("BTC-USD", 1, "spot bitcoin"), "BITB": ("BTC-USD", 1, "spot bitcoin"),
    "ARKB": ("BTC-USD", 1, "spot bitcoin"), "BTC": ("BTC-USD", 1, "spot bitcoin"),
    "BITO": ("BTC-USD", 1, "bitcoin futures"), "BITX": ("BTC-USD", 2, "bitcoin futures"),
    "BITU": ("BTC-USD", 2, "bitcoin futures"), "SBIT": ("BTC-USD", -2, "bitcoin futures"),
    "ETHA": ("ETH-USD", 1, "spot ether"), "FETH": ("ETH-USD", 1, "spot ether"), "ETHE": ("ETH-USD", 1, "spot ether"),
    "ETHU": ("ETH-USD", 2, "ether futures"),
    "VXX": ("^VIX", 1, "short-term VIX futures (not the VIX itself)"),
    "VIXY": ("^VIX", 1, "short-term VIX futures (not the VIX itself)"),
    "UVXY": ("^VIX", 1.5, "short-term VIX futures (not the VIX itself)"),
    "UVIX": ("^VIX", 2, "short-term VIX futures (not the VIX itself)"),
    "SVXY": ("^VIX", -0.5, "short-term VIX futures (not the VIX itself)"),
    "SVIX": ("^VIX", -1, "short-term VIX futures (not the VIX itself)"),
}
_NOT_TICKER = {"ETF", "ETN", "ETNS", "DAILY", "LONG", "SHORT", "BULL", "BEAR", "INDEX", "FUND", "TRUST", "US", "USA",
               "THE", "AND", "OF", "TARGET", "SHARES", "X", "S&P", "MSCI", "FANG", "AI"}
_STOCK_PATTERNS = [re.compile(r"\b(?:Long|Short|Bull|Bear|Inverse)\s+([A-Z][A-Z.]{0,5})\b"),
                   re.compile(r"\bDaily\s+([A-Z][A-Z.]{0,5})\s+(?:Bull|Bear)\b"),
                   re.compile(r"\b\d(?:\.\d+)?[xX]\s+([A-Z][A-Z.]{1,5})\b")]


def _names() -> tuple[dict, dict]:
    """ticker -> name and ticker -> 'Y'/'N' ETF flag from the symbol directory (cached; no network when fresh)."""
    try:
        from .tickers import clean_name, directory
        d = directory()
        return {t: clean_name(n) for t, n in zip(d["ticker"], d["name"])}, dict(zip(d["ticker"], d["etf"]))
    except Exception:
        return {}, {}


def leverage_from_name(name: str) -> float | None:
    """'... Bull 3X ...' -> 3, '... Bear 3X' -> -3, 'ProShares UltraPro Short QQQ' -> -3, 'UltraShort' -> -2,
    'ProShares Ultra ...' -> 2, 'ProShares Short ...' -> -1; None when the name says nothing about leverage."""
    n = str(name or "")
    inverse = bool(re.search(r"\b(Bear|Inverse|UltraShort)\b", n) or re.search(r"\bShort\b(?![- ](Term|Duration|"
                                                                                   r"Maturity|Treasury|Bond|Vol))", n))
    m = re.search(r"(?<![\w.])(\d+(?:\.\d+)?)\s*[xX]\b", n)
    if m:
        L = float(m.group(1))
    elif re.search(r"\bUltraPro\b", n):
        L = 3.0
    elif re.search(r"\bUltra(Short)?\b", n):
        L = 2.0
    elif re.match(r"ProShares Short\b", n) or re.search(r"\b(Bear|Inverse)\b", n):
        L = 1.0
    else:
        return None
    return -L if inverse else L


def stock_from_name(name: str, t: str, names: dict) -> str | None:
    """The single stock a single-stock leveraged product follows ('Direxion Daily TSLA Bull 2X' -> TSLA)."""
    for pat in _STOCK_PATTERNS:
        for m in pat.finditer(str(name or "")):
            c = m.group(1).replace(".", "-").upper()
            if c not in _NOT_TICKER and c != t and c in names:
                return c
    return None


def classify(t: str, names: dict | None = None, flags: dict | None = None) -> dict:
    """{fund, wrapper, name, leverage, underlying, underlying_name, tracks} for one ticker; no network."""
    from ..letf_screen.catalog import CATALOG, PRODUCTS
    t = str(t).upper().strip()
    if names is None or flags is None:
        n0, f0 = _names()
        names = n0 if names is None else names
        flags = f0 if flags is None else flags
    name = str(names.get(t, "") or "")
    wrapper = "ETN" if re.search(r"\bETNs?\b|Exchange[- ]Traded Notes?", name, re.I) else "ETF"
    fund = (flags.get(t) == "Y" or wrapper == "ETN" or t in PRODUCTS or t in SPECIAL or t in CATALOG
            or bool(re.search(r"\bETF\b", name)))
    out = dict(ticker=t, fund=fund, wrapper=wrapper if fund else None, name=name, leverage=None, underlying=None,
               underlying_name="", tracks="", source="")
    if not fund:
        return out
    if t in PRODUCTS:
        p = PRODUCTS[t]
        out.update(leverage=float(p["leverage"]), underlying=p["underlying"], wrapper=p["wrapper"],
                   underlying_name=names.get(p["underlying"], ""), tracks=p["name"], source="leveraged catalog")
    elif t in SPECIAL:
        u, L, what = SPECIAL[t]
        out.update(leverage=float(L), underlying=u, tracks=what, source="product table",
                   underlying_name={"BTC-USD": "Bitcoin", "ETH-USD": "Ether", "^VIX": "CBOE Volatility Index"}.get(u, ""))
    else:
        L = leverage_from_name(name)
        s = stock_from_name(name, t, names)
        if L is not None:
            out["leverage"] = L
        if s:
            out.update(underlying=s, underlying_name=names.get(s, ""),
                       tracks=f"the fund {s}" if flags.get(s) == "Y" else f"one stock ({s})",
                       source="fund name", leverage=out["leverage"] if out["leverage"] is not None else 1.0)
    return out


# ------------------------------------------------------------------------------------------------ holdings
def _ssga(t: str) -> dict | None:
    """Full daily holdings of a SPDR fund from State Street's xlsx (needs openpyxl)."""
    import requests
    r = requests.get(SSGA_URL.format(t=t.lower()), headers=UA, timeout=30)
    if r.status_code != 200 or not r.content.startswith(b"PK"):
        return None
    raw = pd.read_excel(io.BytesIO(r.content), header=None)
    first = raw.iloc[:, 0].map(lambda v: str(v).strip())
    hdr = raw.index[first.eq("Name")]
    if not len(hdr):
        return None
    df = pd.read_excel(io.BytesIO(r.content), skiprows=int(hdr[0]))
    tick = df["Ticker"].map(lambda v: str(v).strip())
    df = df[pd.to_numeric(df["Weight"], errors="coerce").notna() & tick.str.fullmatch(r"[A-Z][A-Z0-9.]{0,6}")]
    asof = ""
    for v in raw.iloc[:6, 1].tolist():
        v = str(v)
        if v.startswith("As of"):
            asof = v.replace("As of", "").strip()
    sec = df["Sector"].map(lambda v: str(v).strip()) if "Sector" in df else pd.Series("", index=df.index)
    rows = [dict(ticker=str(k).replace(".", "-"), name=str(n).title(), weight=float(w) / 100,
                 **({"sector": s} if s not in ("", "nan", "-") else {}))
            for k, n, w, s in zip(df["Ticker"].map(lambda v: str(v).strip()), df["Name"], df["Weight"], sec)]
    return dict(holdings=rows, n_total=len(rows), source="State Street (full daily holdings)", as_of=asof,
                sectors={}, assets={})


def _yahoo(t: str) -> dict | None:
    """Top-10 holdings, sector and asset mix, family and description from Yahoo."""
    import yfinance as yf
    tk = yf.Ticker(t)
    fd = tk.funds_data
    th = fd.top_holdings
    rows = [dict(ticker=str(k).replace(".", "-") if re.fullmatch(r"[A-Z]{1,5}\.[A-Z]", str(k)) else str(k),
                 name=str(r.get("Name", "")), weight=float(r.get("Holding Percent", float("nan"))))
            for k, r in th.iterrows()] if th is not None and len(th) else []
    ov = fd.fund_overview or {}
    return dict(holdings=rows, n_total=None, source="Yahoo Finance (top 10 holdings)", as_of="",
                sectors={k: float(v) for k, v in (fd.sector_weightings or {}).items() if v},
                assets={k: float(v) for k, v in (fd.asset_classes or {}).items() if v},
                family=ov.get("family", ""), category=ov.get("categoryName", ""),
                description=str(fd.description or ""))


def holdings(t: str, cache_dir: Path | None = None, max_age: float = TTL, name: str = "") -> dict:
    """What fund t holds (see module doc); {} when nothing is known. Cached; stale copy when offline."""
    t = str(t).upper()
    p = (cache_dir or CACHE) / f"{t}.json"
    if p.exists() and time.time() - p.stat().st_mtime < max_age:
        try:
            return json.loads(p.read_text())
        except Exception:
            pass
    got = None
    try:
        y = _yahoo(t)
    except Exception:
        y = None
    if t in SSGA or "SPDR" in name or (y and "SPDR" in str(y.get("family", ""))):
        try:
            got = _ssga(t)
        except Exception:
            got = None
        if got and y:
            got.update({k: y[k] for k in ("sectors", "assets", "family", "category", "description")})
    got = got or y
    if got:
        got["fetched"] = time.strftime("%Y-%m-%d %H:%M")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(got))
        return got
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception:
            pass
    return {}


def _is_cashlike(h: dict) -> bool:
    return bool(re.search(r"money market|treasury bill|cash|t-bill|gov(?:ernmen)?t\.? oblig", str(h.get("name", "")), re.I))


def _exposure(w, L) -> float | None:
    """Dollars of a holding per $1 of the product (weight x daily leverage)."""
    try:
        w = float(w)
    except (TypeError, ValueError):
        return None
    return None if w != w else w * (L if L is not None else 1.0)


def _row_exposure(h: dict, L) -> float | None:
    """Exposure per $1 of the product; none for cash / money-market lines (collateral, not a leveraged bet)."""
    return None if _is_cashlike(h) else _exposure(h.get("weight"), L)


def look_through(t: str, names: dict | None = None, flags: dict | None = None,
                 cache_dir: Path | None = None) -> dict:
    """classify(t) plus own holdings, and the underlying's holdings when the product only mirrors it.

    Adds: own (holdings dict), rows (list of holdings to show: ticker, name, weight, exposure = weight x leverage),
    rows_from (the fund whose holdings 'rows' are), note."""
    if names is None or flags is None:
        n0, f0 = _names()
        names = n0 if names is None else names
        flags = f0 if flags is None else flags
    c = classify(t, names, flags)
    if not c["fund"]:
        return c
    own = holdings(c["ticker"], cache_dir, name=c["name"])
    c["own"] = own
    L = c["leverage"]
    und = c["underlying"]
    stock_rows = [h for h in own.get("holdings", []) if not _is_cashlike(h)]
    # a leveraged note / fund that holds another ETF (GDXU -> GDX, GDXJ): treat its main ETF holding as underlying
    if not und and L not in (None, 1.0) and stock_rows:
        top = max(stock_rows, key=lambda h: h.get("weight") or 0)
        if (top.get("weight") or 0) >= 0.5 and classify(top["ticker"], names, flags)["fund"]:
            und = top["ticker"]
            c.update(underlying=und, underlying_name=names.get(und, top.get("name", "")),
                     tracks=c["tracks"] or f"mainly {und}", source=c["source"] or "fund holdings")
    mirror = und and (L not in (None, 1.0) or c["wrapper"] == "ETN" or not stock_rows)
    c["rows_from"] = c["ticker"]
    c["rows"] = [dict(h, exposure=_row_exposure(h, L)) for h in own.get("holdings", [])]
    c["note"] = ""
    if mirror:
        uc = classify(und, names, flags)
        if uc["fund"]:
            uh = holdings(und, cache_dir, name=uc["name"])
            if uh.get("holdings"):
                c["rows_from"] = und
                c["und_holdings"] = uh
                c["rows"] = [dict(h, exposure=_row_exposure(h, L)) for h in uh["holdings"]]
                c["note"] = (f"{c['ticker']} holds swaps, futures or cash rather than the stocks themselves, so these "
                             f"are the holdings of {und}, the fund it tracks" if not stock_rows else
                             f"holdings of {und}, the fund {c['ticker']} tracks")
        else:                                       # a single stock, coin or index
            c["rows_from"] = und
            c["rows"] = [dict(ticker=und, name=c["underlying_name"] or names.get(und, ""), weight=1.0,
                              exposure=L if L is not None else 1.0)]
            c["note"] = f"{c['ticker']} follows one underlying: {und}"
    return c
