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
        rows.append(dict(strategy=s, rank=r["rank"], of=r["of"], p_top=r["p_top"], p_bottom=r["p_bottom"],
                         mu=r["mu"], cvar=r.get("cvar"), sigma_h=r.get("sigma_h"), weight=r["weight"],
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
    keep = ["rank", "ticker", "theme", "weight", "p_top", "p_bottom", "mu", "cvar", "price", "target_20d",
            "signals"]
    return d[[c for c in keep if c in d]].rename(columns={"signals": "why"}), src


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
