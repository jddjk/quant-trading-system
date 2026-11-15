"""Hourly market-intelligence report.

    qts intel [--hours 1] [--no-ai]          (the autopilot runs it every hour when enabled)

Contents:
  1. market snapshot: Nasdaq-100, S&P 500, VIX, 10-year yield, trend vs 200-day average
  2. your portfolio and candidates first: their new filings and news
  3. all new SEC filings of listed companies since the last report, grouped by sector, each with company class
     (mega/large/mid/small/micro-cap, growth, profitable), a 0-100 risk score with reasons (failing / scam signs),
     what the filing means, and an AI summary for the most important ones
Output: <data folder>/intel/<date>/<HHMM>.md and intel/latest.json (dashboard tab "Market intel").
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from ..config import ROOT
from . import classify, edgar

TONE = {-2: "very negative", -1: "negative", 0: "neutral", 1: "positive", 2: "very positive"}


def _prices(tickers: list[str]) -> dict:
    if not tickers:
        return {}
    import yfinance as yf
    out = {}
    for i in range(0, len(tickers), 150):
        chunk = tickers[i:i + 150]
        try:
            d = yf.download(chunk, period="5d", auto_adjust=False, progress=False)["Close"]
            if isinstance(d, pd.Series):
                d = d.to_frame(chunk[0])
            last = d.ffill().iloc[-1]
            out.update({k: float(v) for k, v in last.items() if np.isfinite(v)})
        except Exception as e:
            print(f"[intel] prices: {e}")
    return out


def market_snapshot() -> dict:
    import yfinance as yf
    try:
        d = yf.download(["QQQ", "SPY", "^VIX", "^TNX"], period="400d", auto_adjust=True, progress=False)["Close"].ffill()
    except Exception as e:
        return {"error": str(e)}
    out = {}
    for t in d:
        s = d[t].dropna()
        if len(s) < 2:
            continue
        out[t] = dict(last=float(s.iloc[-1]), day=float(s.iloc[-1] / s.iloc[-2] - 1),
                      vs_200d=float(s.iloc[-1] / s.tail(200).mean() - 1) if t in ("QQQ", "SPY") else None)
    return out


def watchlist() -> tuple[set, str | None]:
    """Holdings + candidates of the armed strategy (or all previews)."""
    out, strat = set(), None
    try:
        from ..brokers.live import armed_strategies, load_state
        a = armed_strategies("toss")
        if a:
            strat = a[0][0]
            st = load_state("toss", strat)
            out |= set(st.get("positions", {})) | set(st.get("last_targets") or {})
    except Exception:
        pass
    pdir = ROOT / "previews"
    for d in ([pdir / strat] if strat else list(pdir.glob("*"))) if pdir.exists() else []:
        for f in ("latest.csv", "targets.csv"):
            p = d / f
            if p.exists():
                df = pd.read_csv(p)
                col = "ticker" if "ticker" in df else df.columns[0]
                if "rank" in df:
                    df = df.sort_values("rank").head(25)
                out |= set(df[col].astype(str))
    return out - {"SHY"}, strat


def build(hours: float = 1.0, ai: bool | None = None, max_ai: int | None = None, filings=None, prices=None,
          now=None) -> dict:
    from ..fees import settings
    cfg = settings()
    ai = cfg.get("intel_ai", True) if ai is None else ai
    max_ai = int(cfg.get("intel_ai_max", 15) if max_ai is None else max_ai)
    now = now or datetime.now(timezone.utc)
    state_p = ROOT / "intel" / "seen.json"
    seen = set(json.loads(state_p.read_text())) if state_p.exists() else set()
    tick = edgar.tickers()
    raw = filings if filings is not None else edgar.current_filings()
    cutoff = now - timedelta(hours=max(hours, 0.25))
    new = []
    for f in raw:
        if f["cik"] not in tick or f["accession"] in seen:
            continue
        try:
            t = datetime.fromisoformat(f["updated"])
        except Exception:
            t = now
        if t < cutoff and seen:                       # first run: take the whole feed
            continue
        f["ticker"], f["title"] = tick[f["cik"]]
        new.append(f)
    watch, strat = watchlist()
    px = prices if prices is not None else _prices(sorted({f["ticker"] for f in new} | watch))
    rows = []
    for f in new:
        info = edgar.company(f["cik"])
        facts = edgar.facts(f["cik"])
        prof = classify.profile(facts, px.get(f["ticker"]), [tuple(x) for x in info.get("forms", [])])
        ex = classify.explain(f["form"], f["items"])
        rows.append(dict(ticker=f["ticker"], company=f["company"], sector=classify.sector(info.get("sic")),
                         industry=info.get("sic_desc"), form=f["form"], items=f["items"], time=f["updated"],
                         url=f["url"], accession=f["accession"], price=px.get(f["ticker"]),
                         meaning=ex["meaning"], tone=TONE[max(-2, min(2, ex["tone"]))], materiality=ex["materiality"],
                         mine=f["ticker"] in watch, **prof))
    # AI analysis: portfolio first, then red flags, then materiality
    used = 0
    if ai:
        from . import ai as A
        if A.available():
            order = sorted(rows, key=lambda r: (not r["mine"], -r["risk_score"] // 25, -r["materiality"]))
            for r in order:
                if used >= max_ai:
                    break
                if r["materiality"] < 2 and not r["mine"]:
                    continue
                try:
                    txt, trunc = edgar.filing_text(r["url"])
                except Exception:
                    continue
                res = A.analyse(dict(r, items=r["items"]), txt, trunc, cfg.get("intel_ai_model"))
                if res:
                    r["ai"] = res
                    used += 1
        else:
            ai = False
    news = {}
    try:
        from ..news import news_scores
        ns = news_scores(sorted(watch)[:40]) if watch else {}
        news = {t: v for t, v in ns.items() if v.get("n")}
    except Exception as e:
        news = {"_error": str(e)[:200]}
    snap = market_snapshot()
    out = dict(generated=now.isoformat(), hours=hours, strategy=strat, market=snap, filings=rows, news=news,
               ai_enabled=bool(ai), ai_used=used, watchlist=sorted(watch))
    stamp = now.astimezone().strftime("%Y-%m-%d/%H%M")
    d = ROOT / "intel" / stamp.split("/")[0]
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{stamp.split('/')[1]}.md").write_text(to_markdown(out))
    (ROOT / "intel" / "latest.json").write_text(json.dumps(out, default=str))
    seen |= {r["accession"] for r in rows}
    state_p.write_text(json.dumps(sorted(seen)[-20000:]))
    return out


def to_markdown(o: dict) -> str:
    L = [f"# Market intel {o['generated'][:16].replace('T', ' ')} UTC", ""]
    m = o.get("market") or {}
    if m and "error" not in m:
        names = {"QQQ": "Nasdaq-100 (QQQ)", "SPY": "S&P 500 (SPY)", "^VIX": "VIX", "^TNX": "10y yield x10"}
        L += ["## Market", ""] + [
            f"* {names.get(k, k)}: {v['last']:,.2f} ({v['day']:+.1%} today"
            + (f", {v['vs_200d']:+.1%} vs 200-day average" if v.get("vs_200d") is not None else "") + ")"
            for k, v in m.items()] + [""]
    rows = o["filings"]
    mine = [r for r in rows if r["mine"]]
    L += ["## Your holdings and candidates", ""]
    if mine:
        L += [_line(r) for r in mine]
    else:
        L.append("No new filings.")
    news = {k: v for k, v in (o.get("news") or {}).items() if not k.startswith("_")}
    if news:
        L += ["", "**News (last 7 days, score -1..+1):**", ""]
        for t, v in sorted(news.items(), key=lambda kv: -abs(kv[1]["score"]))[:15]:
            L.append(f"* {t} {v['score']:+.2f} ({v['n']} articles): {v.get('headline', '')}")
    risky = [r for r in rows if r["risk_score"] >= 45 or r["tone"] == "very negative"]
    if risky:
        L += ["", "## Red flags", ""] + [_line(r) for r in sorted(risky, key=lambda r: -r["risk_score"])]
    L += ["", f"## All new filings by sector ({len(rows)})", ""]
    for sec in sorted({r["sector"] for r in rows}):
        L += [f"### {sec}", ""]
        for r in sorted([r for r in rows if r["sector"] == sec], key=lambda r: (-r["materiality"], r["company"])):
            L.append(_line(r))
        L.append("")
    L += ["", f"AI analysis: {'on, ' + str(o['ai_used']) + ' filings' if o['ai_enabled'] else 'off (no API key)'}. "
              "Risk score: rule-based from SEC data (0 = healthy, 45+ = likely failing / high risk). Not advice."]
    return "\n".join(L)


def _line(r: dict) -> str:
    cap = f"${r['mcap'] / 1e9:,.1f}B" if r.get("mcap") else "n/a"
    s = (f"* **{r['ticker']}** {r['company']} [{', '.join(r['tags'])}, {cap}, risk {r['risk_score']} "
         f"{r['status']}] {r['form']}: {r['meaning']} ({r['tone']})")
    if r["flags"]:
        s += f"  \n  flags: {'; '.join(r['flags'])}"
    if r.get("ai"):
        a = r["ai"]
        s += f"  \n  AI ({a['sentiment']}, {a['materiality']}): {a['summary']}"
        if a.get("red_flags"):
            s += f"  \n  AI red flags: {'; '.join(a['red_flags'])}"
    return s + f"  \n  [{r['url']}]({r['url']})"
