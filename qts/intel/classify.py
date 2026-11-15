"""Company classification and disclosure meaning, from SEC data only (transparent rules, no AI needed).

  sector(sic)                      SIC industry code -> broad sector
  profile(facts, price, filings)   size class, growth, health flags and a 0-100 risk score with reasons
  explain(form, items)             plain-language meaning and tone of a filing
"""
from __future__ import annotations

from datetime import date, datetime

SIC_SECTORS = [
    ((100, 999), "Materials"), ((1000, 1499), "Materials"), ((1311, 1389), "Energy"), ((1500, 1799), "Industrials"),
    ((2000, 2199), "Consumer Staples"), ((2200, 2399), "Consumer Discretionary"), ((2400, 2799), "Materials"),
    ((2800, 2829), "Materials"), ((2830, 2836), "Health Care"), ((2840, 2899), "Consumer Staples"),
    ((2900, 2999), "Energy"), ((3000, 3569), "Industrials"), ((3570, 3579), "Technology"),
    ((3580, 3659), "Industrials"), ((3660, 3699), "Technology"), ((3700, 3799), "Industrials"),
    ((3800, 3829), "Industrials"), ((3830, 3851), "Health Care"), ((3852, 3999), "Industrials"),
    ((4000, 4799), "Industrials"), ((4800, 4899), "Communication"), ((4900, 4999), "Utilities"),
    ((5000, 5199), "Industrials"), ((5200, 5999), "Consumer Discretionary"), ((6000, 6499), "Financials"),
    ((6500, 6599), "Real Estate"), ((6700, 6797), "Financials"), ((6798, 6798), "Real Estate"),
    ((6799, 6799), "Financials"), ((7000, 7369), "Consumer Discretionary"), ((7370, 7379), "Technology"),
    ((7380, 7999), "Consumer Discretionary"), ((8000, 8099), "Health Care"), ((8100, 8999), "Industrials"),
]


def sector(sic) -> str:
    try:
        s = int(sic)
    except (TypeError, ValueError):
        return "Other"
    if 1311 <= s <= 1389 or 2900 <= s <= 2999:
        return "Energy"
    if 2830 <= s <= 2836:
        return "Health Care"
    if s == 6798:
        return "Real Estate"
    for (a, b), name in SIC_SECTORS:
        if a <= s <= b:
            return name
    return "Other"


def size_class(mcap: float | None) -> str:
    if not mcap:
        return "unknown size"
    if mcap >= 200e9:
        return "mega-cap"
    if mcap >= 10e9:
        return "large-cap"
    if mcap >= 2e9:
        return "mid-cap"
    if mcap >= 300e6:
        return "small-cap"
    return "micro-cap"


def _yoy(v):
    return (v[0] / v[1] - 1) if v and v[1] not in (None, 0) and v[0] is not None and v[1] > 0 else None


def profile(f: dict, price: float | None, forms: list | None = None) -> dict:
    """f: edgar.facts(); forms: [(form, date)] recent filings. Returns tags, risk score (0 good .. 100 bad)."""
    forms = forms or []
    shares = (f.get("shares") or [None])[0]
    mcap = shares * price if shares and price else None
    rev_g = _yoy(f.get("revenue"))
    sh_g = _yoy(f.get("shares"))
    ni = (f.get("net_income") or [None])[0]
    cash = (f.get("cash") or [None])[0]
    ocf = (f.get("op_cash_flow") or [None])[0]
    eq = (f.get("equity") or [None])[0]
    rev = (f.get("revenue") or [None])[0]
    one_year_ago = str(date.today().replace(year=date.today().year - 1))
    recent = [x for x in forms if x[1] >= one_year_ago]
    n = lambda *fs: sum(1 for x in recent if x[0] in fs)                       # noqa: E731
    flags, score = [], 0
    rules = [
        (price is not None and price < 1.0, 20, "share price below $1 (delisting risk)"),
        (eq is not None and eq < 0, 15, "negative shareholders' equity"),
        (cash is not None and ocf is not None and ocf < 0 and cash < -ocf, 15, "less than 1 year of cash at the current burn"),
        (sh_g is not None and sh_g > 0.3, 15, f"share count up {sh_g:.0%} in a year (heavy dilution)" if sh_g else ""),
        (n("NT 10-K", "NT 10-Q") > 0, 15, "filed late (NT 10-K / NT 10-Q)"),
        (n("S-1", "S-3", "424B4", "424B5", "424B3") >= 3, 10, "frequent share offerings"),
        (rev is not None and rev < 5e6 and (mcap or 0) > 500e6, 10, "tiny revenue vs. market value"),
        (rev is None and ni is not None and ni < 0, 5, "no reported revenue, losing money"),
        (n("8-K") > 25, 5, "unusually many 8-K filings"),
    ]
    for cond, pts, why in rules:
        if cond:
            score += pts
            flags.append(why)
    tags = [size_class(mcap)]
    if rev_g is not None and rev_g > 0.20:
        tags.append("growth")
    elif rev_g is not None and rev_g < -0.10:
        tags.append("shrinking")
    if ni is not None and ni > 0 and ocf and ocf > 0:
        tags.append("profitable")
    status = ("likely failing / high risk" if score >= 45 else "speculative" if score >= 25 else
              "watch" if score >= 10 else "healthy")
    return dict(mcap=mcap, revenue_growth=rev_g, share_growth=sh_g, risk_score=min(score, 100), status=status,
                tags=tags, flags=flags)


# 8-K items: meaning, tone (-2 very negative .. +2 positive), materiality (1 low .. 3 high)
ITEMS = {
    "1.01": ("entered a material agreement", 0, 2), "1.02": ("ended a material agreement", -1, 2),
    "1.03": ("BANKRUPTCY or receivership", -2, 3), "1.05": ("material cybersecurity incident", -2, 3),
    "2.01": ("completed an acquisition or sale of assets", 0, 2), "2.02": ("quarterly results released", 0, 3),
    "2.03": ("took on a material debt obligation", -1, 2), "2.04": ("debt acceleration / default trigger", -2, 3),
    "2.05": ("restructuring / exit costs", -1, 2), "2.06": ("material impairment (write-down)", -2, 2),
    "3.01": ("DELISTING notice or failed listing rule", -2, 3), "3.02": ("unregistered sale of shares (dilution)", -1, 2),
    "3.03": ("change to shareholders' rights", -1, 2), "4.01": ("CHANGED AUDITOR", -1, 3),
    "4.02": ("past financial statements CAN'T BE RELIED ON (restatement)", -2, 3),
    "5.01": ("change in control", 0, 3), "5.02": ("director / officer departure or appointment", -1, 2),
    "5.03": ("bylaw / fiscal-year change (incl. reverse splits)", 0, 1), "5.07": ("shareholder vote results", 0, 1),
    "7.01": ("Regulation FD disclosure (presentation / update)", 0, 1), "8.01": ("other events", 0, 1),
    "9.01": ("financial statements and exhibits", 0, 0),
}
FORMS = {
    "10-K": ("annual report", 0, 2), "10-Q": ("quarterly report", 0, 2), "S-1": ("IPO / share registration", -1, 2),
    "424B4": ("share offering prospectus (dilution)", -1, 2), "SC 13D": ("activist / 5%+ owner stake", 1, 2),
    "NT 10-K": ("LATE annual report", -2, 3), "NT 10-Q": ("LATE quarterly report", -2, 3),
    "6-K": ("foreign issuer report", 0, 1), "4": ("insider transaction", 0, 1),
}


def explain(form: str, items: list[str]) -> dict:
    if form.startswith("8-K"):
        parts = [ITEMS.get(i, (f"item {i}", 0, 1)) for i in items if i != "9.01"] or [("8-K", 0, 1)]
        return dict(meaning="; ".join(p[0] for p in parts), tone=min(p[1] for p in parts),
                    materiality=max(p[2] for p in parts))
    m, t, mat = FORMS.get(form, (form, 0, 1))
    return dict(meaning=m, tone=t, materiality=mat)
