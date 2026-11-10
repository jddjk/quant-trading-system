"""Company news -> sentiment score per ticker, for live decisions and the candidate ranking.

Sources (used in this order, all optional; at least Yahoo works without any key):
  * Alpaca news (Benzinga)  - set APCA_API_KEY_ID / APCA_API_SECRET_KEY (free account); also streamed in real
                              time by qts/newsstream.py
  * Finnhub company news   - set FINNHUB_API_KEY (free key at finnhub.io; 60 calls/min)
  * Yahoo Finance news     - via yfinance, no key (about the latest 10-20 headlines per ticker)
Scoring:
  * default: a finance lexicon with phrase rules and negation (beats / misses estimates, raises / cuts guidance,
    upgrade / downgrade, FDA approval / rejection, lawsuit, probe, recall, buyback, ...), headline counted
    twice as much as the summary;
  * optional: FinBERT (QTS_NEWS_MODEL=finbert, needs `pip install transformers torch`; ~400 MB download).
Per ticker: articles from the last `days` days, de-duplicated by title, time-decayed (half-life 36 h):
    score = sum(w_i s_i) / sum(w_i) * min(1, n / 3)        in [-1, 1]   (few articles -> shrunk toward 0)
Results are cached in <data folder>/news/<date>.json, so the same decision can be replayed and audited.

There is no free point-in-time news archive for 2016-2026, so this overlay is NOT backtested.
"""
from __future__ import annotations

import json
import math
import os
import re
import time
from datetime import datetime, timedelta, timezone

from ..config import ROOT

POS_PHRASES = {
    "beats estimates": 2, "beat estimates": 2, "tops estimates": 2, "beats expectations": 2, "tops expectations": 2,
    "raises guidance": 3, "raised guidance": 3, "raises outlook": 3, "boosts outlook": 3, "raises forecast": 3,
    "record revenue": 2, "record profit": 2, "upgrade": 2, "upgraded": 2, "price target raised": 2,
    "raises price target": 2, "fda approval": 3, "fda approves": 3, "wins contract": 2, "awarded contract": 2,
    "buyback": 1, "share repurchase": 1, "dividend increase": 1, "raises dividend": 1, "strong demand": 2,
    "partnership": 1, "acquire": 0.5, "all-time high": 1, "outperform": 1, "overweight": 1, "breakthrough": 1,
    "surge": 1.5, "surges": 1.5, "soar": 1.5, "soars": 1.5, "beat": 1.5, "jumps": 1, "rallies": 1, "gains": 0.5, "beats": 1.5, "strong": 0.5,
    "growth": 0.3, "profit": 0.3, "bullish": 1, "expands": 0.5, "launches": 0.3,
}
NEG_PHRASES = {
    "misses estimates": 2, "missed estimates": 2, "misses expectations": 2, "falls short": 2,
    "cuts guidance": 3, "lowers guidance": 3, "cut guidance": 3, "lowers outlook": 3, "weak guidance": 3,
    "cuts forecast": 3, "downgrade": 2, "downgraded": 2, "price target cut": 2, "lowers price target": 2,
    "fda rejects": 3, "complete response letter": 3, "lawsuit": 1.5, "sued": 1.5, "class action": 1.5,
    "probe": 2, "investigation": 1.5, "sec charges": 3, "subpoena": 2, "fraud": 3, "recall": 2,
    "short seller": 2, "short report": 2, "accounting": 1, "restatement": 3, "delisting": 3, "bankruptcy": 3,
    "layoffs": 1, "job cuts": 1, "export ban": 2, "export restrictions": 2, "tariff": 1, "antitrust": 1.5,
    "halts": 1.5, "plunges": 2, "tumbles": 1.5, "sinks": 1.5, "slumps": 1.5, "falls": 0.7, "drops": 0.7,
    "miss": 1.5, "misses": 1.5, "plunge": 2, "tumble": 1.5, "weak": 0.7, "bearish": 1, "underperform": 1, "underweight": 1, "sell rating": 1.5,
    "warning": 1, "dilution": 1.5, "secondary offering": 1.5, "stock offering": 1.5, "resigns": 1, "loss": 0.5,
}
NEGATORS = ("not ", "no ", "fails to ", "failed to ", "didn't ", "did not ", "despite ")
HALF_LIFE_H = 36.0


# ----------------------------------------------------------------------------- scoring
def lexicon_score(text: str) -> float:
    """[-1, 1] from phrase matches; a negator within 3 words before a phrase flips it."""
    t = " " + re.sub(r"[^a-z0-9%\- ]+", " ", (text or "").lower()) + " "
    pos = neg = 0.0
    for book, sign in ((POS_PHRASES, 1), (NEG_PHRASES, -1)):
        for ph, w in book.items():
            for m in re.finditer(r"(?<![a-z])" + re.escape(ph) + r"(?![a-z])", t):
                before = t[max(0, m.start() - 20):m.start()]
                flip = any(n in before for n in NEGATORS)
                s = -sign if flip else sign
                if s > 0:
                    pos += w
                else:
                    neg += w
    if pos == neg == 0:
        return 0.0
    return (pos - neg) / (pos + neg + 1.0)


_FINBERT = None


def finbert_score(texts: list[str]) -> list[float]:
    global _FINBERT
    if _FINBERT is None:
        from transformers import pipeline
        _FINBERT = pipeline("text-classification", model="ProsusAI/finbert", top_k=None, truncation=True)
    out = []
    for res in _FINBERT(texts):
        d = {r["label"].lower(): r["score"] for r in res}
        out.append(float(d.get("positive", 0) - d.get("negative", 0)))
    return out


def score_articles(arts: list[dict]) -> list[float]:
    if os.environ.get("QTS_NEWS_MODEL", "").lower() == "finbert":
        try:
            h = finbert_score([a["title"] for a in arts])
            s = finbert_score([a.get("summary") or a["title"] for a in arts])
            return [(2 * a + b) / 3 for a, b in zip(h, s)]
        except Exception as e:
            print(f"[news] FinBERT unavailable ({e}); using the lexicon")
    return [max(-1.0, min(1.0, (2 * lexicon_score(a["title"]) + lexicon_score(a.get("summary", ""))) / 3 * 1.5))
            for a in arts]


# ----------------------------------------------------------------------------- sources
def _yahoo(ticker: str) -> list[dict]:
    import yfinance as yf
    out = []
    for it in yf.Ticker(ticker).news or []:
        c = it.get("content") or it
        title = c.get("title") or ""
        when = c.get("pubDate") or c.get("displayTime")
        if when:
            ts = datetime.fromisoformat(str(when).replace("Z", "+00:00"))
        elif it.get("providerPublishTime"):
            ts = datetime.fromtimestamp(int(it["providerPublishTime"]), timezone.utc)
        else:
            continue
        src = (c.get("provider") or {}).get("displayName") if isinstance(c.get("provider"), dict) else it.get("publisher")
        url = ((c.get("canonicalUrl") or {}).get("url") if isinstance(c.get("canonicalUrl"), dict) else it.get("link"))
        out.append(dict(title=title, summary=c.get("summary") or "", time=ts.isoformat(), source=src or "yahoo",
                        url=url or ""))
    return out


def _finnhub(ticker: str, days: int) -> list[dict]:
    import requests
    key = os.environ.get("FINNHUB_API_KEY")
    if not key:
        return []
    to = datetime.now(timezone.utc).date()
    r = requests.get("https://finnhub.io/api/v1/company-news", timeout=20,
                     params={"symbol": ticker.replace("-", "."), "from": str(to - timedelta(days=days)), "to": str(to),
                             "token": key})
    if r.status_code == 429:
        time.sleep(2)
        return []
    r.raise_for_status()
    return [dict(title=a.get("headline", ""), summary=a.get("summary", ""), source=a.get("source", "finnhub"),
                 time=datetime.fromtimestamp(int(a["datetime"]), timezone.utc).isoformat(), url=a.get("url", ""))
            for a in r.json() or [] if a.get("datetime")]


def _alpaca(ticker: str, days: int) -> list[dict]:
    """Alpaca market-data news (Benzinga), same feed as the real-time stream; used as the polling backup."""
    import requests
    k, s = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not k or not s:
        return []
    start = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = requests.get("https://data.alpaca.markets/v1beta1/news", timeout=20,
                     headers={"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s},
                     params={"symbols": ticker.replace("-", "."), "start": start, "limit": 50, "sort": "desc"})
    r.raise_for_status()
    return [dict(title=a.get("headline", ""), summary=a.get("summary", ""), source=a.get("source", "benzinga"),
                 time=a["created_at"].replace("Z", "+00:00"), url=a.get("url", ""))
            for a in (r.json() or {}).get("news", []) if a.get("created_at")]


SOURCES = [("alpaca", _alpaca), ("finnhub", _finnhub), ("yahoo", lambda t, d: _yahoo(t))]


def fetch(ticker: str, days: int = 7, sources=None) -> list[dict]:
    arts, seen = [], set()
    for name, fn in (sources or SOURCES):
        try:
            got = fn(ticker, days)
        except Exception as e:
            print(f"[news] {name} {ticker}: {str(e)[:120]}")
            got = []
        for a in got:
            k = re.sub(r"\W+", "", a["title"].lower())[:80]
            if a["title"] and k not in seen:
                seen.add(k)
                arts.append(a)
    return arts


# ----------------------------------------------------------------------------- aggregate
def aggregate(arts: list[dict], now: datetime, days: int = 7) -> dict:
    now = now if now.tzinfo else now.replace(tzinfo=timezone.utc)
    arts = [a for a in arts if 0 <= (now - datetime.fromisoformat(a["time"])).total_seconds() <= days * 86400]
    if not arts:
        return dict(score=0.0, n=0, headline="")
    s = score_articles(arts)
    w = [0.5 ** ((now - datetime.fromisoformat(a["time"])).total_seconds() / 3600 / HALF_LIFE_H) for a in arts]
    raw = sum(wi * si for wi, si in zip(w, s)) / max(sum(w), 1e-9)
    score = max(-1.0, min(1.0, raw * min(1.0, len(arts) / 3)))
    i = max(range(len(arts)), key=lambda k: abs(s[k]) * w[k])
    return dict(score=round(score, 4), n=len(arts), headline=arts[i]["title"][:160],
                items=[dict(title=a["title"][:160], time=a["time"], source=a.get("source", ""), s=round(si, 3))
                       for a, si in sorted(zip(arts, s), key=lambda x: x[0]["time"], reverse=True)[:8]])


def news_scores(tickers: list[str], asof=None, days: int = 7, sources=None, cache: bool = True) -> dict:
    """{ticker: {score, n, headline, items}}. Cached per decision date in <data>/news/<date>.json."""
    key = str(getattr(asof, "date", lambda: asof)()) if asof is not None else str(datetime.now().date())
    path = ROOT / "news" / f"{key}.json"
    cached = json.loads(path.read_text()) if cache and path.exists() else {}
    now = datetime.now(timezone.utc)
    todo = [t for t in tickers if t not in cached]
    for t in todo:
        cached[t] = aggregate(fetch(t, days, sources), now, days)
    if cache and todo:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cached, indent=1))
    return {t: cached[t] for t in tickers}
