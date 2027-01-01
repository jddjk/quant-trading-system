"""Everything the dashboard knows about one ticker (no Streamlit here, so it can be tested):

* model_ranks(t): its rank in every strategy's latest ranking (daily preview or last decision; ~100 stocks each)
* screen_row(t): its rank among all US-listed non-financial stocks in the value / warning-sign screen
* letf_row(t): its row in the leveraged-ETF screener
* intel(t): its new SEC filings and news in the latest market-intel report
* positions(t): simulated holdings in each paper account
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ..config import PAPER_DIR, ROOT


SCORE_NOTE = ("score = what the rank is sorted by: E[20d excess] plus a bonus that grows with upside/downside (the model's "
              "expected gain divided by its expected loss, raised when the trends of all time frames point up). "
              "Compare scores within one model only.")


def outside_verdict(rank, weight) -> str:
    """What a what-if rank means for a ticker outside the 100-stock list: the accounts never buy it."""
    if pd.notna(weight) and weight > 0:
        then = f"would get {weight:.1%}"
    elif pd.notna(rank) and rank <= 40:
        then = "a candidate (top 40), not picked"
    else:
        then = "not attractive now"
    return f"never bought (not in the list); if it were: {then}"


def strategies_with_rankings() -> list[str]:
    s = set()
    pv = ROOT / "previews"
    if pv.exists():
        s |= {d.name for d in pv.iterdir() if (d / "latest.csv").exists()}
    if PAPER_DIR.exists():
        s |= {d.name for d in PAPER_DIR.iterdir() if (d / "candidates.csv").exists()}
    return sorted(s)


def model_ranks(t: str, price: float | None = None) -> pd.DataFrame:
    from ..paper.lookup import lookup
    rows = []
    for s in strategies_with_rankings():
        try:
            r = lookup(t, s)
        except Exception as e:                                    # one broken file must not hide the others
            rows.append(dict(strategy=s, rank=None, note=f"error: {e}"))
            continue
        if not r.get("found"):
            continue
        rows.append(dict(strategy=s, rank=r["rank"], of=r["of"], alpha=r.get("alpha"), p_top=r["p_top"],
                         p_bottom=r["p_bottom"], mu=r["mu"], cvar=r.get("cvar"), sigma_h=r.get("sigma_h"), weight=r["weight"],
                         verdict=r["verdict"], why=r["signals"], source=r["source"],
                         **{k: r.get(k) for k in LEVELS}))
    return fill_levels(pd.DataFrame(rows), price)


LEVELS = ("price", "expected_20d", "entry_limit", "target_20d", "good_case_20d", "bad_case_20d")


def fill_levels(df: pd.DataFrame, price: float | None = None) -> pd.DataFrame:
    """Price levels for rows from a decision's candidate list (no prices there), as the daily preview computes
    them: the latest close a preview has for the stock (else `price`, e.g. the last quote) and the preview's typical
    20-day drift of the list (else 1%)."""
    if df.empty or "target_20d" not in df or df["target_20d"].notna().all():
        return df
    from ..paper.extra_rank import levels
    have = df.dropna(subset=["price"])
    if len(have):
        price = float(have["price"].iloc[0])
    if price is None or not price == price:
        return df
    drift = 0.01
    pv = ROOT / "previews"
    for s in list(have["strategy"]) + (sorted(x.name for x in pv.iterdir()) if pv.exists() else []):
        m = pv / s / "meta.json"
        if m.exists():
            try:
                drift = float(json.loads(m.read_text()).get("universe_drift_20d", drift))
                break
            except Exception:
                pass
    df = df.copy()
    for i in df.index[df["target_20d"].isna()]:
        x = df.loc[i]
        if pd.notna(x["mu"]):
            lv = levels(price, float(x["mu"]), float(x["sigma_h"]) if pd.notna(x.get("sigma_h")) else 0.0,
                        float(x["cvar"]) if pd.notna(x.get("cvar")) else 0.0, drift)
            for k in LEVELS:
                df.at[i, k] = lv[k]
    return df


def rankings_stamp() -> float:
    """Latest modification time of the files model_ranks reads (a cache key for the dashboard)."""
    m = 0.0
    for d, f in ((ROOT / "previews", "latest.csv"), (PAPER_DIR, "candidates.csv")):
        if d.exists():
            for x in d.iterdir():
                p = x / f
                if p.exists():
                    m = max(m, p.stat().st_mtime)
    return m


def extra_ranks(t: str) -> tuple[pd.DataFrame, dict | None]:
    """On-demand model scores for a stock outside the 100-stock lists (qts.paper.extra_rank), if computed."""
    from ..paper.extra_rank import cached
    c = cached(t)
    if not c:
        return pd.DataFrame(), None
    rows = [dict(strategy=s, **v) for s, v in c.get("strategies", {}).items()]
    return pd.DataFrame(rows), c


def full_model_ranking(strategy: str) -> tuple[pd.DataFrame | None, str]:
    """All stocks of one strategy's latest ranking, rank order, with the reasons."""
    from ..paper.lookup import ranking
    from ..universe import TICKER_THEME
    df, src = ranking(strategy)
    if df is None:
        return None, src
    d = df.reset_index().sort_values("rank")
    d["theme"] = d["ticker"].map(lambda x: TICKER_THEME.get(x, ""))
    keep = ["rank", "ticker", "theme", "alpha", "mu", "G", "weight", "p_top", "p_bottom", "cvar", "price", "target_20d",
            "signals"]
    return d[[c for c in keep if c in d]].rename(
        columns={"signals": "why", "alpha": "score", "G": "upside/downside"}), src


def screen_row(t: str, screen: pd.DataFrame | None) -> dict:
    from ..research.stock_screen import lookup
    return lookup(t, screen)


def letf_row(t: str) -> dict | None:
    p = ROOT / "letf_screen" / "latest.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p)
    h = d[d["ticker"] == t.upper()]
    return None if h.empty else h.iloc[0].to_dict() | {"of": len(d)}


def letf_any(t: str, classify=None, score=None) -> dict | None:
    """The leveraged-ETF screener's row for t; for a leveraged / inverse product the screener's catalog does not
    hold (RAMZ, single-stock and theme products), the same row computed on the fly (qts.letf_screen.any_product),
    with ok=False and the reason when it cannot be scored. None for anything that is not a leveraged product."""
    r = letf_row(t)
    if r:
        return r | {"ok": True, "in_screen": True}
    if classify is None:
        from .funds import classify
    c = classify(t)
    L, u = c.get("leverage"), c.get("underlying")
    if not c.get("fund") or L is None or L == 1 or not u:
        return None
    if score is None:
        from ..letf_screen.any_product import score_product as score
    try:
        r = score(t, u, L, c.get("name") or t, c.get("wrapper") or "ETF")
    except Exception as e:
        r = dict(ok=False, ticker=t, underlying=u, leverage=L, why=f"error: {e}")
    return r | {"in_screen": False}


def letf_head(r: dict) -> str:
    """The screener block's one-line heading (the numbers go in letf_tables)."""
    L = float(r.get("leverage") or 0)
    if not r.get("ok"):
        return f"**Leveraged-ETF screener** · {L:g}x {r.get('underlying', '')} · not scored: {r.get('why', '')}"
    if r.get("in_screen"):
        where = f"rank **{r['rank']} / {r['of']}**" + (" · on the shortlist" if str(r.get("shortlist")).lower() == "true"
                                                       else "")
    elif r.get("would_rank"):
        where = f"would rank **{r['would_rank']} / {r['of']}** by score (not in the screener's list: scored on the fly)"
    else:
        where = "not in the screener's list: scored on the fly"
    return f"**Leveraged-ETF screener** · {L:g}x {r.get('underlying', '')} · {where}"


def letf_tables(r: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(key figures: item / value, price scenarios: scenario / price / vs now / trading days / what happens) for a
    screener row; empty frames when it was not scored."""
    if not r.get("ok"):
        return pd.DataFrame(), pd.DataFrame()
    u = r.get("underlying", "")
    pct = lambda v: f"{v:+.1%}" if v == v and v is not None else "-"            # noqa: E731
    facts = [("Underlying trend", f"{u} {r['trend']} for {r['trend_age_days']} days"),
             (f"{u} vs its 200-day average", pct(r["index_vs_200d"])),
             (f"{u} volatility (yearly)", f"{r['index_vol']:.0%}" if r.get("index_vol") == r.get("index_vol") else "-"),
             ("Expected 1-month return", pct(r["exp_1m"])),
             ("P(up in 1 month)", f"{r['p_up_1m']:.0%}"),
             ("1-month range (25th / 75th pct)", f"{pct(r.get('bear_1m', float('nan')))} / "
                                                 f"{pct(r.get('bull_1m', float('nan')))}")]
    if r.get("trend_alive_1m") == r.get("trend_alive_1m") and r.get("trend_alive_1m") is not None:
        facts.append(("Trend still on after 1 / 3 months", f"{r['trend_alive_1m']:.0%} / {r['trend_alive_3m']:.0%}"))
    if isinstance(r.get("note"), str) and r["note"]:
        facts.append(("Note", r["note"]))
    F = pd.DataFrame(facts, columns=["item", "value"])
    price = r.get("price")
    if not (price == price and price):
        return F, pd.DataFrame()
    fav = bool(r.get("favourable"))
    what = ({"bull": f"{u}'s trend runs strongly on", "base": f"{u}'s trend runs on as usual",
             "bear": f"{u}'s trend breaks"} if fav else
            {"bull": f"{u}'s trend flips", "base": f"{u}'s trend runs on as usual",
             "bear": f"{u}'s trend runs strongly on"})
    rows = [dict(scenario=k.capitalize(), price=r[f"target_{k}"], vs_now=r[f"target_{k}"] / price - 1,
                 days=r.get(f"days_{k}"), what=what[k]) for k in ("bear", "base", "bull")]
    when = r.get("price_date") or r.get("asof")
    rows.insert(0, dict(scenario="Now", price=price, vs_now=0.0, days=None,
                        what=f"last close ({when})" if isinstance(when, str) and when else "last price"))
    tf = r.get("trend_flip_price")
    if tf == tf and tf is not None:
        rows.append(dict(scenario="Trend flips at", price=tf, vs_now=tf / price - 1, days=None,
                         what=f"{u} back at its 200-day average"))
    return F, pd.DataFrame(rows)


def range_table(vr: dict) -> pd.DataFrame:
    """The no-model 20-day price range (qts.paper.extra_rank.vol_range) as scenario / price / vs now."""
    p = vr["price"]
    rows = [("Now", p, "last close"),
            ("20-day center", vr["target_20d"], "the list's typical drift; no view on the stock"),
            ("Good case", vr["good_case_20d"], "about the 90th percentile of its own 20-day moves"),
            ("Bad case", vr["bad_case_20d"], "average of its worst 5% of 20-day moves")]
    return pd.DataFrame([dict(scenario=a, price=b, vs_now=b / p - 1, what=c) for a, b, c in rows])


def letf_text(r: dict) -> str:
    """One markdown paragraph for a screener row (letf_any)."""
    L = float(r.get("leverage") or 0)
    head = f"**Leveraged-ETF screener**: {L:g}x {r.get('underlying', '')}"
    if not r.get("ok"):
        return head + f" · not scored: {r.get('why', '')}"
    if r.get("in_screen"):
        head = f"**Leveraged-ETF screener**: rank {r['rank']} / {r['of']} · {L:g}x {r.get('name', '')}"
    elif r.get("would_rank"):
        head += f" · would rank {r['would_rank']} / {r['of']} by score (not in the screener's list: scored on the fly)"
    else:
        head += " · not in the screener's list: scored on the fly"
    parts = [head, f"{r.get('underlying', '')} trend {r['trend']} ({r['trend_age_days']} days, "
                   f"{r['index_vs_200d']:+.1%} vs its 200-day average)",
             f"1-month expectation {r['exp_1m']:+.1%}, P(up) {r['p_up_1m']:.0%}"]
    px = r.get("price")
    if px == px and px:
        parts.append(f"targets bear / base / bull **\\${r['target_bear']:,.2f} / \\${r['target_base']:,.2f} / "
                     f"\\${r['target_bull']:,.2f}** (base in about {r['days_base']} trading days, from "
                     f"\\${px:,.2f})")
        if r.get("trend_flip_price") == r.get("trend_flip_price"):
            parts.append(f"trend flips near \\${r['trend_flip_price']:,.2f}")
    if str(r.get("shortlist")).lower() == "true":                # a bool, or numpy's from the screen's CSV
        parts.append("on the shortlist")
    if isinstance(r.get("note"), str) and r["note"]:             # an empty note reads back from the CSV as NaN
        parts.append(r["note"])
    return " · ".join(parts)


def intel(t: str) -> tuple[pd.DataFrame, dict | None]:
    p = ROOT / "intel" / "latest.json"
    if not p.exists():
        return pd.DataFrame(), None
    R = json.loads(p.read_text())
    F = pd.DataFrame(R.get("filings", []))
    F = F[F["ticker"] == t.upper()] if len(F) and "ticker" in F else pd.DataFrame()
    return F, (R.get("news") or {}).get(t.upper())


def positions(t: str, paper_dir: Path | None = None) -> pd.DataFrame:
    rows = []
    pdir = paper_dir or PAPER_DIR
    if pdir.exists():
        for d in sorted(pdir.iterdir()):
            sp = d / "state.json"
            if not sp.exists():
                continue
            try:
                sh = json.loads(sp.read_text())["engine"]["portfolio"]["shares"]
            except Exception:
                continue
            if sh.get(t.upper()):
                rows.append(dict(account=d.name, shares=sh[t.upper()]))
    return pd.DataFrame(rows)
