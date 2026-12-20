"""SEC EDGAR access (free, no key). SEC asks every automated client to identify itself:
set SEC_USER_AGENT to "Your Name your@email" (docs/INTEL.md). Requests are throttled to < 10 per second.

  current_filings(forms)    newest filings of the given form types (the EDGAR "latest filings" feed)
  tickers()                 CIK -> (ticker, company name) for exchange-listed companies
  company(cik)              SIC industry, exchanges, recent filing history
  facts(cik)                key XBRL numbers: revenue (2 years), net income, cash, operating cash flow,
                            equity, shares outstanding
  filing_text(url)          plain text of a filing's main document and press-release exhibit
"""
from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from html import unescape
from xml.etree import ElementTree as ET

import requests

from ..config import CACHE_DIR

class SecSetupError(RuntimeError):
    pass


def UA() -> str:
    from ..config import user_env
    ua = user_env("SEC_USER_AGENT")
    if "@" not in ua:
        raise SecSetupError('SEC requires a contact in the User-Agent. Set it once: setx SEC_USER_AGENT '
                            '"Your Name your@email.com" (then open a new window). See docs/INTEL.md.')
    return ua
_last = [0.0]
ATOM = "{http://www.w3.org/2005/Atom}"


def get(url: str, timeout: int = 30) -> requests.Response:
    wait = 0.12 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    r = requests.get(url, headers={"User-Agent": UA(), "Accept-Encoding": "gzip, deflate"}, timeout=timeout)
    r.raise_for_status()
    return r


def _cached(name: str, max_age_h: float, fetch):
    p = CACHE_DIR / "edgar" / f"{name}.json"
    if p.exists() and time.time() - p.stat().st_mtime < max_age_h * 3600:
        return json.loads(p.read_text())
    data = fetch()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data))
    return data


def tickers() -> dict:
    raw = _cached("company_tickers", 24, lambda: get("https://www.sec.gov/files/company_tickers.json").json())
    out = {}
    for v in raw.values():                    # listed by size; the first ticker per company is the main share class
        t = v["ticker"]
        cik = int(v["cik_str"])
        if cik in out and not (out[cik][0].endswith(("W", "WS", "U", "R")) and len(out[cik][0]) > 4):
            continue
        out[cik] = (t, v["title"])
    return out


def current_filings(forms=("8-K", "10-Q", "10-K", "S-1", "424B4", "SC 13D", "NT 10-K", "NT 10-Q", "6-K"),
                    count: int = 100) -> list[dict]:
    out = []
    for f in forms:
        url = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type="
               f"{requests.utils.quote(f)}&company=&dateb=&owner=include&start=0&count={count}&output=atom")
        try:
            root = ET.fromstring(get(url).content)
        except Exception as e:
            print(f"[edgar] {f}: {e}")
            continue
        for e in root.findall(f"{ATOM}entry"):
            title = e.findtext(f"{ATOM}title") or ""
            m = re.match(r"(.+?) - (.+?) \((\d{10})\) \((\w+)\)", title)
            if not m or m.group(4) not in ("Filer", "Subject"):
                continue
            summary = unescape(e.findtext(f"{ATOM}summary") or "")
            items = re.findall(r"Item (\d+\.\d+)", summary)
            link = e.find(f"{ATOM}link").attrib.get("href", "")
            out.append(dict(form=m.group(1).strip(), company=m.group(2).strip(), cik=int(m.group(3)),
                            updated=e.findtext(f"{ATOM}updated"), items=sorted(set(items)), url=link,
                            accession=re.search(r"(\d{10}-\d{2}-\d{6})", e.findtext(f"{ATOM}id") or link or "")
                            and re.search(r"(\d{10}-\d{2}-\d{6})", e.findtext(f"{ATOM}id") or link).group(1)))
    seen, uniq = set(), []
    for x in sorted(out, key=lambda x: x["updated"] or "", reverse=True):
        k = (x["accession"], x["cik"])
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    return uniq


def company(cik: int) -> dict:
    def fetch():
        j = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
        rec = j.get("filings", {}).get("recent", {})
        return dict(name=j.get("name"), sic=j.get("sic"), sic_desc=j.get("sicDescription"),
                    exchanges=j.get("exchanges"), tickers=j.get("tickers"),
                    forms=list(zip(rec.get("form", [])[:400], rec.get("filingDate", [])[:400])))
    return _cached(f"sub_{cik}", 24, fetch)


FACT_TAGS = {
    "revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
                "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "net_income": ["NetIncomeLoss"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
    "op_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
}


def facts(cik: int) -> dict:
    def fetch():
        try:
            j = get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", timeout=60).json()
        except Exception:
            return {}
        g = j.get("facts", {})
        out = {}
        for key, tags in FACT_TAGS.items():
            best = None
            for t in tags:
                units = g.get("us-gaap", {}).get(t, {}).get("units", {}).get("USD")
                if not units:
                    continue
                ann = [u for u in units if u.get("form") in ("10-K", "20-F", "10-K/A")]
                if key not in ("cash", "equity"):                  # flows: full-year periods only
                    ann = [u for u in ann if u.get("start") and
                           330 <= (datetime.fromisoformat(u["end"]) - datetime.fromisoformat(u["start"])).days <= 380]
                by_end = {}
                for u in sorted(ann, key=lambda u: u.get("filed", "")):
                    by_end[u["end"]] = u["val"]                     # latest filing wins (restatements)
                if by_end and (best is None or max(by_end) > max(best)):
                    best = by_end
            if best:
                ends = sorted(best)
                out[key] = [best[ends[-1]], best[ends[-2]] if len(ends) > 1 else None, ends[-1]]
        sh = g.get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
        if sh:
            sh = sorted(sh, key=lambda u: u["end"])
            out["shares"] = [sh[-1]["val"], next((u["val"] for u in reversed(sh[:-1])
                                                   if u["end"][:4] < sh[-1]["end"][:4]), None), sh[-1]["end"]]
        return out
    return _cached(f"facts_{cik}", 24 * 7, fetch)


def _html_text(html: str) -> str:
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    txt = re.sub(r"(?s)<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", unescape(txt)).strip()


def filing_text(index_url: str, max_chars: int = 60000) -> tuple[str, bool]:
    """Main document + EX-99.x press releases of a filing. Returns (text, truncated)."""
    idx = get(index_url).text
    docs = re.findall(r'href="(/Archives/edgar/data/[^"]+?\.(?:htm|html|txt))"[^<]*</a></td>\s*<td[^>]*>([^<]*)</td>'
                      r'\s*<td[^>]*>([^<]*)</td>', idx)
    picks = []
    for href, desc, typ in docs:
        t = typ.strip().upper()
        if not picks or t.startswith("EX-99"):
            picks.append("https://www.sec.gov" + href.replace("/ix?doc=", ""))
    text = ""
    for u in picks[:3]:
        try:
            text += "\n\n" + _html_text(get(u).text)
        except Exception:
            pass
    text = text.strip()
    return (text[:max_chars], len(text) > max_chars)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
