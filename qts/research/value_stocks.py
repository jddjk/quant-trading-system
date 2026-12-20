"""Stock-level value research: which cheap stocks are really undervalued and which are value traps.

    python -m qts.research.stock_data prices        # once (about an hour): Yahoo prices
    python -m qts.research.stock_data sec           # once: SEC bulk files (SEC_USER_AGENT required)
    python -m qts.research.value_stocks [--out DIR] # signals, backtests, report (minutes)

Question: among stocks that look cheap, do public warning signs separate real bargains from traps (cheap
because they are failing or the numbers are dressed up)? Two tests, all rules fixed before looking at results:

A. Returns (listed stocks, 2012-2026, Yahoo prices). Each month: US common stocks, non-financial, price >= $5,
   market value >= $300M. "Cheap" = top 30% of a value composite (operating income / enterprise value, free
   cash flow / price, earnings / price, book / price; average percentile rank). Within the cheap group a trap
   score counts eight red flags (below). Equal-weight portfolios rebalanced monthly, 0.28% per unit traded.
   Rules are judged on 2012-2018 and checked on 2019-latest.
   Bias: only stocks listed today have Yahoo prices, so traps that went bankrupt or were delisted are missing.
   That flatters the traps; the gap measured here is a lower bound.

B. Blow-ups without survivorship (every SEC filer, 2011-2024 annual reports). Cheap is measured against the
   public float reported on the 10-K cover (no price needed, so delisted companies are included). Outcome:
   bankruptcy (8-K item 1.03) or a delisting notice that is not a merger (item 3.01) within 24 months.
   This measures exactly what part A cannot see.

Red flags (1 point each):
  f_low       Piotroski F-score <= 3 of 9 (profitability, cash flow, leverage, liquidity, margins falling)
  distress    Altman Z'' < 1.1 (distress zone of the book-value version, valid for all industries)
  coverage    operating income < 1.5x interest expense
  accruals    (net income - operating cash flow) / average assets > 5% (profits not backed by cash)
  mscore      Beneish M-score > -1.78 (pattern of earnings manipulation)
  dilution    share count +10% or more in a year (split-adjusted)
  filing      late filing notice (NT 10-K/10-Q) in 12 months, restatement (8-K 4.02) in 24 months, or a
              non-merger delisting notice in 12 months
  momentum    bottom 20% of 12-1 month return (A only; prices are not known in B)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import REPORTS_DIR
from . import stock_data as SD

COST = 0.0028
MIN_PRICE, MIN_MCAP = 5.0, 300e6
MIN_FLOAT = 200e6
CHEAP_Q = 0.30
CLEAN_MAX, TRAP_MIN = 1, 3
START = "2012-07"                    # every filer has XBRL 10-K data from mid-2012
SELECT = ("2012-07", "2018-12")
HOLD = ("2019-01", None)
PERIODS = {"select 2012-18": SELECT, "holdout 2019-": HOLD, "full 2012-": (START, None)}
FLAGS = ["f_low", "distress", "coverage", "accruals", "mscore", "dilution", "filing", "momentum"]
SPLIT_RATIOS = np.array([1.5, 2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 40, 50, 100])


# --------------------------------------------------------------------------------------------- annual records
def _ns(df: pd.DataFrame) -> pd.DataFrame:
    """Same datetime resolution everywhere (parquet and pandas mix ms/us/ns; merge_asof needs one)."""
    for c in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[c]):
            df[c] = df[c].astype("datetime64[ns]")
    return df


def _first(df: pd.DataFrame, item: str) -> pd.DataFrame:
    x = df[df["item"] == item]
    return x.sort_values("filed").drop_duplicates(["cik", "end"])[["cik", "end", "filed", "val"]]


def annual_records(facts: pd.DataFrame) -> pd.DataFrame:
    """One row per company and fiscal year end: the 10-K numbers as first filed, the prior year's numbers,
    and the date the 10-K became public ("available")."""
    facts = _ns(facts.assign(cik=facts["cik"].astype("int64"), item=facts["item"].astype(str)))
    flows = facts[facts["start"].notna()]
    inst = facts[facts["start"].isna()]
    core = flows[flows["item"].isin(["net_income", "revenue", "op_income"])]
    rec = core.groupby(["cik", "end"], observed=True)["filed"].min().rename("available").reset_index()
    for item in sorted(SD.FLOWS | (set(SD.CONCEPTS) - SD.FLOWS - {"shares", "float"})):
        src = flows if item in SD.FLOWS else inst
        x = _first(src, item)
        rec = rec.merge(x.rename(columns={"val": item, "filed": "_f"}), on=["cik", "end"], how="left")
        late = rec["_f"] > rec["available"] + pd.Timedelta(days=30)    # appeared only in a later filing
        rec.loc[late, item] = np.nan
        rec = rec.drop(columns="_f")
    # shares outstanding around the 10-K (cover page count, else the balance sheet count)
    sh = _first(inst, "shares").rename(columns={"end": "share_date", "val": "shares", "filed": "share_filed"})
    rec = rec.dropna(subset=["available"]).sort_values("available")
    rec["_k"] = rec["available"] + pd.Timedelta(days=5)
    rec = pd.merge_asof(rec, sh.sort_values("share_filed"), left_on="_k", right_on="share_filed", by="cik",
                        direction="backward")
    # a filing states share counts on the basis of its filing day: splits before it are already applied
    # (also to prior-period and weighted-average counts), so the split adjustment starts at the filing date
    rec["share_date"] = rec["share_filed"]
    old = (rec["available"] - rec["share_filed"]) > pd.Timedelta(days=400)
    rec.loc[old, "shares"] = np.nan
    rec.loc[old, "share_date"] = pd.NaT
    use_w = rec["shares"].isna() & rec["shares_wavg"].notna()
    rec.loc[use_w, "shares"] = rec.loc[use_w, "shares_wavg"]
    rec.loc[use_w, "share_date"] = rec.loc[use_w, "available"]
    fl = _first(inst, "float").rename(columns={"val": "public_float", "filed": "float_filed",
                                               "end": "float_date"}).sort_values("float_filed")
    rec = pd.merge_asof(rec, fl, left_on="_k", right_on="float_filed", by="cik", direction="backward")
    rec.loc[(rec["available"] - rec["float_filed"]) > pd.Timedelta(days=60), "public_float"] = np.nan
    rec = rec.drop(columns="_k")
    rec = rec.sort_values(["cik", "end"]).reset_index(drop=True)
    # prior fiscal year (330-400 days earlier) of the same company
    prev = rec.groupby("cik").shift(1)
    gap = (rec["end"] - prev["end"]).dt.days
    ok = gap.between(330, 400)
    for c in ["revenue", "gross_profit", "op_income", "net_income", "cfo", "assets", "cur_assets", "cur_liab",
              "lt_debt", "receivables", "ppe", "dna", "sga", "shares", "share_date"]:
        rec[c + "_p"] = prev[c].where(ok)
    return rec.drop_duplicates(["cik", "available"], keep="last")


def _safe_div(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where((b != 0) & np.isfinite(b), a / b, np.nan)


def accounting_flags(r: pd.DataFrame) -> pd.DataFrame:
    """F-score, Z'', coverage, accruals, M-score and raw share growth for each annual record."""
    r = r.copy()
    # EBIT: operating income, else pre-tax income plus interest (many large companies tag no operating income)
    r["ebit"] = r["op_income"].fillna(r["pretax"] + r["interest"].fillna(0))
    ta, ta_p = r["assets"], r["assets_p"]
    debt = r["lt_debt"].fillna(0)
    debt_p = r["lt_debt_p"].fillna(0)
    roa, roa_p = _safe_div(r["net_income"], ta), _safe_div(r["net_income_p"], ta_p)
    gm, gm_p = _safe_div(r["gross_profit"], r["revenue"]), _safe_div(r["gross_profit_p"], r["revenue_p"])
    cr, cr_p = _safe_div(r["cur_assets"], r["cur_liab"]), _safe_div(r["cur_assets_p"], r["cur_liab_p"])
    at, at_p = _safe_div(r["revenue"], ta), _safe_div(r["revenue_p"], ta_p)
    lev, lev_p = _safe_div(debt, ta), _safe_div(debt_p, ta_p)
    growth = _safe_div(r["shares"], r["shares_p"]) - 1
    comps = [roa > 0, r["cfo"].to_numpy(float) > 0, roa > roa_p, r["cfo"].to_numpy(float) > r["net_income"],
             lev <= lev_p, cr > cr_p, growth <= 0.02, gm > gm_p, at > at_p]
    avail = [np.isfinite(roa), r["cfo"].notna().to_numpy(), np.isfinite(roa) & np.isfinite(roa_p),
             r["cfo"].notna().to_numpy() & np.isfinite(roa), np.isfinite(lev) & np.isfinite(lev_p),
             np.isfinite(cr) & np.isfinite(cr_p), np.isfinite(growth), np.isfinite(gm) & np.isfinite(gm_p),
             np.isfinite(at) & np.isfinite(at_p)]
    pts = sum(np.where(a, c, False).astype(float) for c, a in zip(comps, avail))
    n = sum(a.astype(float) for a in avail)
    r["f_score"] = np.where(n >= 6, pts / np.maximum(n, 1) * 9, np.nan)
    liab = r["liabilities"].fillna(ta - r["equity"])
    wc = (r["cur_assets"] - r["cur_liab"]).fillna(0)
    z = (6.56 * _safe_div(wc, ta) + 3.26 * _safe_div(r["retained"].fillna(0), ta)
         + 6.72 * _safe_div(r["ebit"], ta) + 1.05 * _safe_div(r["equity"], liab))
    r["z2"] = np.where(r["equity"].notna() & r["ebit"].notna(), z, np.nan)
    r["int_cover"] = np.where(r["interest"] > 0, _safe_div(r["ebit"], r["interest"]), np.nan)
    r["accrual"] = _safe_div(r["net_income"] - r["cfo"], (ta + ta_p.fillna(ta)) / 2)

    def idx(a, b):
        v = _safe_div(a, b)
        return np.clip(np.where(np.isfinite(v), v, 1.0), 0.2, 5.0)
    dsri = idx(_safe_div(r["receivables"], r["revenue"]), _safe_div(r["receivables_p"], r["revenue_p"]))
    gmi = idx(gm_p, gm)
    aqi = idx(1 - _safe_div(r["cur_assets"] + r["ppe"], ta), 1 - _safe_div(r["cur_assets_p"] + r["ppe_p"], ta_p))
    sgi = idx(r["revenue"], r["revenue_p"])
    depi = idx(_safe_div(r["dna_p"], r["dna_p"] + r["ppe_p"]), _safe_div(r["dna"], r["dna"] + r["ppe"]))
    sgai = idx(_safe_div(r["sga"], r["revenue"]), _safe_div(r["sga_p"], r["revenue_p"]))
    lvgi = idx(_safe_div(r["cur_liab"] + debt, ta), _safe_div(r["cur_liab_p"] + debt_p, ta_p))
    tata = _safe_div(r["net_income"] - r["cfo"], ta)
    m = (-4.84 + 0.920 * dsri + 0.528 * gmi + 0.404 * aqi + 0.892 * sgi + 0.115 * depi - 0.172 * sgai
         + 4.679 * tata - 0.327 * lvgi)
    r["mscore"] = np.where(np.isfinite(tata) & r["revenue_p"].notna(), m, np.nan)
    r["share_growth"] = growth
    return r


def flag_table(r: pd.DataFrame, share_growth: str = "share_growth") -> pd.DataFrame:
    """0/1 red flags from accounting_flags output (NaN where the input is missing)."""
    def f(cond, base):
        return pd.Series(np.where(pd.notna(base), cond, np.nan), index=r.index)
    return pd.DataFrame({
        "f_low": f(r["f_score"] <= 3, r["f_score"]),
        "distress": f(r["z2"] < 1.1, r["z2"]),
        "coverage": f(r["int_cover"] < 1.5, r["int_cover"]),
        "accruals": f(r["accrual"] > 0.05, r["accrual"]),
        "mscore": f(r["mscore"] > -1.78, r["mscore"]),
        "dilution": f(r[share_growth] > 0.10, r[share_growth]),
    })


def split_like(growth: pd.Series) -> pd.Series:
    """True where a share-count jump is within 3% of a common split ratio (only for data without splits)."""
    g = (1 + growth).to_numpy(float)
    near = np.abs(g[:, None] / SPLIT_RATIOS[None, :] - 1).min(axis=1) < 0.03
    return pd.Series(near & np.isfinite(g), index=growth.index)


# --------------------------------------------------------------------------------------------- events
def event_flags(keys: pd.DataFrame, events: pd.DataFrame, date_col: str) -> pd.Series:
    """1 if the company had filing trouble before `date_col` (windows in the module docstring)."""
    out = pd.Series(0.0, index=keys.index)
    for kinds, months in ((("late_10k", "late_10q"), 12), (("restatement",), 24), (("delisting_notice",), 12)):
        e = _ns(events[events["event"].isin(kinds)][["cik", "date"]].dropna().sort_values("date"))
        if e.empty:
            continue
        k = _ns(keys[["cik", date_col]].reset_index().sort_values(date_col))
        m = pd.merge_asof(k, e.rename(columns={"date": "_ev"}), left_on=date_col, right_on="_ev", by="cik",
                          direction="backward", allow_exact_matches=False).set_index("index")
        hit = (m[date_col] - m["_ev"]).dt.days <= months * 30.5
        out = out.where(~hit.reindex(out.index, fill_value=False), 1.0)
    return out


def outcome_within(keys: pd.DataFrame, events: pd.DataFrame, kinds, date_col: str, months: int = 24):
    e = _ns(events[events["event"].isin(kinds)][["cik", "date"]].dropna().sort_values("date"))
    k = _ns(keys[["cik", date_col]].reset_index().sort_values(date_col))
    m = pd.merge_asof(k, e.rename(columns={"date": "_ev"}), left_on=date_col, right_on="_ev", by="cik",
                      direction="forward", allow_exact_matches=False).set_index("index")
    return ((m["_ev"] - m[date_col]).dt.days <= months * 30.5).reindex(keys.index).fillna(False)


# --------------------------------------------------------------------------------------------- prices
def monthly(prices: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Month-end rows per ticker (close, total-return index, dollar volume) and the split events."""
    p = prices.assign(ticker=prices["ticker"].astype(str)).sort_values(["ticker", "date"])
    p = p[(p["close"] > 0) & (p["adj"] > 0)]                       # Yahoo glitches: zero or negative prints
    last = p["date"].max()
    if last < last + pd.offsets.BMonthEnd(0):                      # drop the unfinished current month
        p = p[p["date"].dt.to_period("M") < last.to_period("M")]
    p["dv"] = p["close"].astype(float) * p["volume"].astype(float)
    p["month"] = p["date"].dt.to_period("M")
    g = p.groupby(["ticker", "month"], sort=False)
    m = g.agg(date=("date", "last"), close=("close", "last"), adj=("adj", "last"), dv=("dv", "median"))
    m = m.reset_index().sort_values(["ticker", "month"]).reset_index(drop=True)
    for c in ("close", "adj", "dv"):
        m[c] = m[c].astype(float)
    tg = m.groupby("ticker")
    m["mi"] = m["month"].dt.year * 12 + m["month"].dt.month
    mi = m["mi"]
    consec = (mi - tg["mi"].shift(1)) == 1
    m["ret"] = (m["adj"] / tg["adj"].shift(1) - 1).where(consec)
    m.loc[m["ret"] > 10, "ret"] = np.nan                           # +1000% in a month: bad data, not a return
    m["fwd"] = m.groupby("ticker")["ret"].shift(-1)
    lag12 = tg["adj"].shift(12).where((mi - tg["mi"].shift(12)) == 12)
    lag1 = tg["adj"].shift(1).where(consec)
    m["mom"] = lag1 / lag12 - 1
    lead12 = tg["adj"].shift(-12).where((tg["mi"].shift(-12) - mi) == 12)
    m["fwd12"] = lead12 / m["adj"] - 1
    sp = p[(p["split"] > 0) & (p["split"] != 1)][["ticker", "date", "split"]].copy()
    sp["split"] = sp["split"].astype(float)
    return m, sp


def split_factor(rows: pd.DataFrame, splits: pd.DataFrame, date_col: str) -> pd.Series:
    """Product of split ratios after `date_col` (converts a filing's share count to today's share basis)."""
    s = _ns(splits.sort_values("date").copy())
    s["cum"] = s.groupby("ticker")["split"].cumprod()
    tot = s.groupby("ticker")["cum"].last()
    k = _ns(rows[["ticker", date_col]].reset_index().dropna(subset=[date_col]).sort_values(date_col))
    m = pd.merge_asof(k, s[["ticker", "date", "cum"]], left_on=date_col, right_on="date", by="ticker",
                      direction="backward").set_index("index")
    before = m["cum"].fillna(1.0)
    after = tot.reindex(m["ticker"]).fillna(1.0).to_numpy() / before
    return after.reindex(rows.index)


# --------------------------------------------------------------------------------------------- panel
def mcap_check(x: pd.DataFrame, m: pd.DataFrame) -> pd.DataFrame:
    """Drop stock-months whose market value is implausible: XBRL share counts tagged in the wrong unit and
    Yahoo price errors exist. Check against the public float in dollars from the 10-K cover, moved with the
    price since then (market value / float is 1 to a few times; 0.7-8 accepted); without a float, against the weighted
    average share count of the same 10-K; and daily dollar volume must be at least 0.01% of market value."""
    fm = m[["ticker", "month", "close"]].rename(columns={"month": "_fm", "close": "_fc"})
    x = x.assign(_fm=x["float_date"].dt.to_period("M")).merge(fm, on=["ticker", "_fm"], how="left")
    ratio = x["mcap"] / (x["public_float"] * x["close"] / x["_fc"])
    by_shares = (x["shares"] / x["shares_wavg"]).between(0.5, 2.0)
    ok = np.where(ratio.notna() & np.isfinite(ratio), ratio.between(0.7, 8), by_shares)
    if "dv" in x:                       # a real stock trades at least 0.01% of its value on a typical day
        ok = ok & ~(x["dv"] / x["mcap"] < 1e-4).to_numpy()
    x = x.drop(columns=["_fm", "_fc"])
    x.attrs["mcap_dropped"] = float(1 - np.mean(ok))
    return x[ok & x["mcap"].notna()].copy()


def _rank(df: pd.DataFrame, col: str, by: str = "month") -> pd.Series:
    return df.groupby(by)[col].rank(pct=True)


def build_panel(m: pd.DataFrame, splits: pd.DataFrame, rec: pd.DataFrame, tickers: pd.DataFrame,
                companies: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """Monthly stock panel with the latest annual record known at each month end, value composite, flags."""
    tk = tickers.drop_duplicates("cik")[["yahoo", "cik"]].rename(columns={"yahoo": "ticker"})
    tk["cik"] = tk["cik"].astype("int64")
    x = m.merge(tk, on="ticker", how="inner")
    x = x[x["month"] >= pd.Period(START, "M") - 13]
    x = _ns(x.sort_values("date"))
    r = _ns(rec.sort_values("available").copy())
    r["cik"] = r["cik"].astype("int64")
    x = pd.merge_asof(x, r, left_on="date", right_on="available", by="cik", direction="backward")
    x = x[(x["date"] - x["available"]).dt.days <= 550]                       # no 10-K for 18 months: drop
    sic = companies["sic"].reindex(x["cik"]).to_numpy()
    # financials and real estate; no SIC code at all is mostly funds and BDCs
    x = x[~((sic >= 6000) & (sic < 7000)) & np.isfinite(sic)].copy()
    x["F_sh"] = split_factor(x, splits, "share_date")
    x["F_shp"] = split_factor(x, splits, "share_date_p")
    x["mcap"] = x["close"] * x["shares"] * x["F_sh"]
    x = mcap_check(x, m)
    adj_growth = (x["shares"] * x["F_sh"]) / (x["shares_p"] * x["F_shp"]) - 1
    x["share_growth_adj"] = adj_growth
    debt = x["lt_debt"].fillna(0) + x["st_debt"].fillna(0)
    ev = x["mcap"] + debt - x["cash"].fillna(0)
    x["ebit_ev"] = _safe_div(x["ebit"], ev.where(ev > 0))
    x["fcf_p"] = _safe_div(x["cfo"] - x["capex"].fillna(0), x["mcap"])
    x["e_p"] = _safe_div(x["net_income"], x["mcap"])
    x["b_m"] = _safe_div(x["equity"], x["mcap"])
    x["uni"] = (x["close"] >= MIN_PRICE) & (x["mcap"] >= MIN_MCAP) & x["month"].ge(pd.Period(START, "M"))
    x = x[x["uni"]].copy()
    ratios = ["ebit_ev", "fcf_p", "e_p", "b_m"]
    rk = pd.concat([_rank(x, c) for c in ratios], axis=1)
    x["value"] = rk.mean(axis=1).where(rk.notna().sum(axis=1) >= 3)
    x = x[x["value"].notna()].copy()
    x["value_rank"] = _rank(x, "value")
    fl = flag_table(x, "share_growth_adj")
    for c in fl:
        x[c] = fl[c]
    x["filing"] = event_flags(x, events, "date")
    x["momentum"] = np.where(x["mom"].notna(), _rank(x, "mom") <= 0.20, np.nan)
    x["trap"] = x[FLAGS].fillna(0).sum(axis=1)
    x["n_flags"] = x[FLAGS].notna().sum(axis=1)
    q = pd.concat([_rank(x, "f_score"), _rank(x, "z2"), 1 - _rank(x, "accrual"),
                   1 - _rank(x, "share_growth_adj"), _rank(x, "mom")], axis=1)
    x["quality"] = q.mean(axis=1)
    x["cheap"] = x["value_rank"] >= 1 - CHEAP_Q
    x["dear"] = x["value_rank"] <= CHEAP_Q
    x["fwd"] = x["fwd"].fillna(0.0)                      # gap in a listed stock's prices: flat
    return x.reset_index(drop=True)


# --------------------------------------------------------------------------------------------- portfolios
def month_end(periods) -> pd.DatetimeIndex:
    return pd.PeriodIndex(periods).to_timestamp() + pd.offsets.MonthEnd(0)


def portfolio(x: pd.DataFrame, mask: pd.Series, weight: str = "ew", top: int | None = None,
              by: str = "value") -> pd.DataFrame:
    """Monthly portfolio of the stocks in `mask` (optionally the `top` by `by`): gross and net return of the
    following month, holdings, turnover, share of holdings that lose >= 50% in the next 12 months."""
    s = x[mask.reindex(x.index, fill_value=False)]
    if top:
        s = s.sort_values(by, ascending=False).groupby("month").head(top)
    if s.empty:
        return pd.DataFrame(columns=["gross", "turnover", "n", "blowup", "net"], dtype=float)
    w = (s["mcap"] if weight == "vw" else pd.Series(1.0, index=s.index))
    w = w / w.groupby(s["month"]).transform("sum")
    s = s.assign(w=w)
    gross = (s["w"] * s["fwd"]).groupby(s["month"]).sum()
    wide = s.pivot_table(index="month", columns="ticker", values="w", aggfunc="sum").fillna(0)
    months = pd.period_range(wide.index.min(), wide.index.max(), freq="M")
    wide = wide.reindex(months, fill_value=0)
    turn = wide.diff().abs().sum(axis=1)
    turn.iloc[0] = 1.0
    blow = s.dropna(subset=["fwd12"]).assign(b=lambda d: d["fwd12"] <= -0.5)
    out = pd.DataFrame({"gross": gross.reindex(months).fillna(0), "turnover": turn,
                        "n": s.groupby("month").size().reindex(months).fillna(0),
                        "blowup": blow.groupby("month")["b"].mean().reindex(months)})
    out["net"] = out["gross"] - COST * out["turnover"]
    out.index = month_end(out.index + 1)                                  # return earned in the next month
    return out


def strategies(x: pd.DataFrame) -> dict[str, pd.DataFrame]:
    c = x["cheap"]
    qr = x[c].groupby("month")["quality"].rank(pct=True).reindex(x.index)
    return {
        "all stocks (EW)": portfolio(x, x["uni"]),
        "all stocks (VW)": portfolio(x, x["uni"], "vw"),
        "expensive 30%": portfolio(x, x["dear"]),
        "cheap 30%": portfolio(x, c),
        "cheap 30% (VW)": portfolio(x, c, "vw"),
        f"cheap, clean (<= {CLEAN_MAX} flags)": portfolio(x, c & (x["trap"] <= CLEAN_MAX)),
        "cheap, 2 flags": portfolio(x, c & (x["trap"] == 2)),
        f"cheap, trap (>= {TRAP_MIN} flags)": portfolio(x, c & (x["trap"] >= TRAP_MIN)),
        f"cheap, clean (VW)": portfolio(x, c & (x["trap"] <= CLEAN_MAX), "vw"),
        "cheap, quality top half": portfolio(x, c & (qr >= 0.5)),
        "50 cheapest": portfolio(x, x["uni"], top=50),
        "50 cheapest, clean": portfolio(x, x["trap"] <= CLEAN_MAX, top=50),
        "50 cheapest, 0 flags": portfolio(x, x["trap"] == 0, top=50),
    }


def stats(r: pd.Series, rf: pd.Series, bench: pd.Series | None = None) -> dict:
    r = r.dropna()
    if len(r) < 12:
        return {}
    f = rf.reindex(r.index).fillna(0)
    nav = (1 + r).cumprod()
    yrs = len(r) / 12
    ex = r - f
    out = {"months": len(r), "cagr": nav.iloc[-1] ** (1 / yrs) - 1, "vol": r.std() * np.sqrt(12),
           "sharpe": ex.mean() / ex.std() * np.sqrt(12) if ex.std() > 0 else np.nan,
           "mdd": (nav / nav.cummax() - 1).min()}
    if bench is not None:
        d = (r - bench.reindex(r.index)).dropna()
        out["vs_bench"] = d.mean() * 12
        out["t_vs_bench"] = d.mean() / d.std() * np.sqrt(len(d)) if d.std() > 0 else np.nan
    return out


def evaluate(books: dict[str, pd.DataFrame], rf: pd.Series, spy: pd.Series) -> pd.DataFrame:
    rows = []
    bench = books["cheap 30%"]["net"]
    for pname, (a, b) in PERIODS.items():
        for name, bk in books.items():
            s = bk.loc[a:b] if b else bk.loc[a:]
            st = stats(s["net"], rf, bench)
            st_spy = stats(spy.reindex(s.index), rf)
            if not st:
                continue
            rows.append({"period": pname, "strategy": name, **st, "gross_cagr": stats(s["gross"], rf)["cagr"],
                         "spy_cagr": st_spy.get("cagr"), "holdings": s["n"].mean(),
                         "turnover_yr": s["turnover"].mean() * 12, "blowup_12m": s["blowup"].mean()})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- part B
def blowup_study(rec: pd.DataFrame, companies: pd.DataFrame, events: pd.DataFrame) -> tuple[pd.DataFrame,
                                                                                           pd.DataFrame]:
    """Every 10-K of every non-financial filer with a public float: cheap vs float, flags, blow-ups."""
    r = accounting_flags(rec)
    r = r[r["public_float"].notna() & (r["public_float"] > 0)].copy()
    sic = companies["sic"].reindex(r["cik"]).to_numpy()
    r = r[~((sic >= 6000) & (sic < 7000)) & np.isfinite(sic)].copy()
    r["year"] = r["available"].dt.year
    r = r[(r["year"] >= 2011) & (r["available"] <= events["date"].max() - pd.Timedelta(days=731))].copy()
    sl = split_like(r["share_growth"])
    r["share_growth_b"] = r["share_growth"].where(~sl)
    fl = flag_table(r, "share_growth_b")
    for c in fl:
        r[c] = fl[c]
    r["filing"] = event_flags(r, events, "available")
    flags_b = [f for f in FLAGS if f != "momentum"]
    r["trap"] = r[flags_b].fillna(0).sum(axis=1)
    fv = r["public_float"]
    debt = r["lt_debt"].fillna(0) + r["st_debt"].fillna(0)
    ratios = pd.DataFrame({"ebit_ev": _safe_div(r["ebit"], (fv + debt - r["cash"].fillna(0)).where(
        lambda v: v > 0)), "fcf_p": _safe_div(r["cfo"] - r["capex"].fillna(0), fv),
        "e_p": _safe_div(r["net_income"], fv), "b_m": _safe_div(r["equity"], fv)}, index=r.index)
    rk = ratios.groupby(r["year"]).rank(pct=True)
    r["value"] = rk.mean(axis=1).where(rk.notna().sum(axis=1) >= 3)
    r["big"] = fv >= MIN_FLOAT
    r["value_rank"] = r.groupby(["year", "big"])["value"].rank(pct=True)
    r["cheap"] = r["value_rank"] >= 1 - CHEAP_Q
    r["bankruptcy"] = outcome_within(r, events, ["bankruptcy"], "available")
    r["delist"] = outcome_within(r, events, ["delisting_notice"], "available")
    r["blowup"] = r["bankruptcy"] | r["delist"]
    r["late"] = outcome_within(r, events, ["late_10k"], "available")
    rows = []
    for pname, (a, b) in {"select 2011-18": (2011, 2018), "holdout 2019-24": (2019, 2024),
                          "all 2011-24": (2011, 2024)}.items():
        for size, sm in (("float >= $200M", r["big"]), ("all sizes", pd.Series(True, index=r.index))):
            base = r[sm & r["year"].between(a, b) & r["value"].notna()]
            groups = {"all": base, "cheap 30%": base[base["cheap"]],
                      f"cheap, clean (<= {CLEAN_MAX})": base[base["cheap"] & (base["trap"] <= CLEAN_MAX)],
                      "cheap, 2 flags": base[base["cheap"] & (base["trap"] == 2)],
                      f"cheap, trap (>= {TRAP_MIN})": base[base["cheap"] & (base["trap"] >= TRAP_MIN)]}
            for g, d in groups.items():
                rows.append({"period": pname, "size": size, "group": g, "reports": len(d),
                             "bankruptcy_24m": d["bankruptcy"].mean(), "delisting_24m": d["delist"].mean(),
                             "blowup_24m": d["blowup"].mean(), "late_10k_24m": d["late"].mean()})
    by_flag = []
    base = r[r["big"] & r["cheap"]]
    for f in flags_b:
        for v in (0.0, 1.0):
            d = base[base[f] == v]
            by_flag.append({"flag": f, "value": int(v), "reports": len(d), "blowup_24m": d["blowup"].mean()})
    return pd.DataFrame(rows), pd.DataFrame(by_flag)


# --------------------------------------------------------------------------------------------- report
def _md(df: pd.DataFrame, pct=(), num=(), dec=2) -> str:
    d = df.copy()
    for c in d.columns:
        if c in pct:
            d[c] = d[c].map(lambda v: "" if pd.isna(v) else f"{v * 100:.1f}%")
        elif c in num or pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda v: "" if pd.isna(v) else f"{v:.{dec}f}")
    d = d.astype(object).where(d.notna(), "").astype(str).apply(lambda s: s.str.replace("|", "\\|", regex=False))
    head = "| " + " | ".join(d.columns) + " |\n|" + "---|" * len(d.columns) + "\n"
    return head + "\n".join("| " + " | ".join(r) + " |" for r in d.to_numpy())


def flag_returns(x: pd.DataFrame, rf: pd.Series) -> pd.DataFrame:
    """Each flag alone inside the cheap group: CAGR of cheap stocks with vs without the flag."""
    rows = []
    c = x["cheap"]
    for f in FLAGS:
        for pname, (a, b) in PERIODS.items():
            out = {"flag": f, "period": pname, "share_flagged": x.loc[c, f].mean()}
            for v, lab in ((0.0, "without"), (1.0, "with")):
                bk = portfolio(x, c & (x[f] == v))
                s = bk.loc[a:b] if b else bk.loc[a:]
                st = stats(s["net"], rf)
                out[f"cagr_{lab}"] = st.get("cagr")
                out[f"blowup_{lab}"] = s["blowup"].mean()
            rows.append(out)
    return pd.DataFrame(rows)


def latest_picks(x: pd.DataFrame, names: pd.Series, n: int = 25) -> pd.DataFrame:
    last = x[x["month"] == x["month"].max()]
    p = last[last["trap"] <= CLEAN_MAX].sort_values("value", ascending=False).head(n)
    return pd.DataFrame({"ticker": p["ticker"], "company": names.reindex(p["cik"]).to_numpy(),
                         "mcap_bn": p["mcap"] / 1e9, "ebit_ev": p["ebit_ev"], "fcf_yield": p["fcf_p"],
                         "e_p": p["e_p"], "f_score": p["f_score"], "flags": p["trap"]})


SCREEN_COLS = ["month", "date", "ticker", "cik", "close", "mcap", "dv", "end", "available", "revenue", "ebit",
               "net_income", "ebit_ev", "fcf_p", "e_p", "b_m", "value", "value_rank", "quality", "f_score", "z2",
               "int_cover", "accrual", "share_growth_adj", "mom", "trap", "n_flags"] + FLAGS   # mscore: the flag


def screen_snapshot(x: pd.DataFrame, companies: pd.DataFrame, names: pd.Series) -> pd.DataFrame:
    """Latest month of the panel with the numbers behind each rank (read by the dashboard's stock screen)."""
    last = x[x["month"] == x["month"].max()]
    s = last[[c for c in SCREEN_COLS if c in last]].copy()
    s["month"] = s["month"].astype(str)
    s["sic"] = companies["sic"].reindex(s["cik"]).to_numpy()
    s["company"] = names.reindex(s["cik"]).to_numpy()
    for c in FLAGS:
        s[c] = s[c].astype(float)
    return s.reset_index(drop=True)


def report(res: pd.DataFrame, flags: pd.DataFrame, blow: pd.DataFrame, byflag: pd.DataFrame,
           picks: pd.DataFrame, info: dict) -> str:
    keep = ["strategy", "cagr", "gross_cagr", "spy_cagr", "vol", "sharpe", "mdd", "vs_bench", "t_vs_bench",
            "holdings", "turnover_yr", "blowup_12m"]
    pc = ("cagr", "gross_cagr", "spy_cagr", "vol", "mdd", "vs_bench", "blowup_12m", "bankruptcy_24m",
          "delisting_24m", "blowup_24m", "late_10k_24m", "share_flagged", "cagr_without", "cagr_with",
          "blowup_without", "blowup_with", "ebit_ev", "fcf_yield", "e_p")
    s = ["# Stock-level value and value traps (generated)", "",
         f"Generated by `python -m qts.research.value_stocks`. Data: {info['data']}.", "",
         "## A. Returns of listed stocks (net of 0.28% per unit traded; vs_bench = annual return vs the "
         "cheap 30% portfolio; blowup_12m = share of holdings that lost >= 50% in the next 12 months)", ""]
    for p in PERIODS:
        s += [f"### {p}", "", _md(res[res.period == p][keep], pct=pc), ""]
    s += ["## Each flag alone inside the cheap 30%", "", _md(flags, pct=pc), "",
          "## B. Blow-ups of every SEC filer (survivorship-free; 24 months after the 10-K)", "",
          _md(blow, pct=pc), "", "### Each flag alone (cheap 30%, float >= $200M, all years)", "",
          _md(byflag, pct=pc), "", f"## Cheapest clean stocks at {info['last_month']} (not advice; a check "
          "that the screen picks plausible companies)", "", _md(picks, pct=pc), ""]
    return "\n".join(s)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPORTS_DIR / "value"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sec = SD.DATA / "sec"
    facts = pd.read_parquet(sec / "facts.parquet")
    events = pd.read_parquet(sec / "events.parquet")
    companies = pd.read_parquet(sec / "companies.parquet")
    names = pd.read_parquet(sec / "names.parquet")["name"]
    tickers = pd.read_csv(sec / "tickers.csv")
    print("[value_stocks] annual records", flush=True)
    rec = annual_records(facts)
    del facts
    rec = accounting_flags(rec)
    print(f"[value_stocks] {len(rec)} annual records, {rec.cik.nunique()} companies", flush=True)
    blow, byflag = blowup_study(rec, companies, events)
    print("[value_stocks] prices", flush=True)
    m, splits = monthly(SD.load_prices())
    x = build_panel(m, splits, rec, tickers, companies, events)
    print(f"[value_stocks] panel: {len(x)} stock-months, {x.ticker.nunique()} stocks, "
          f"{x.groupby('month').size().median():.0f} per month", flush=True)
    import yfinance as yf
    bm = yf.download(["SPY", "^IRX"], start="2011-01-01", interval="1mo", auto_adjust=True, progress=False)
    bm.index = month_end(pd.to_datetime(bm.index).to_period("M"))
    spy = bm["Close"]["SPY"].pct_change()
    rf = (bm["Close"]["^IRX"] / 100 / 12).shift(1)
    books = strategies(x)
    res = evaluate(books, rf, spy)
    flags = flag_returns(x, rf)
    picks = latest_picks(x, names)
    info = {"data": f"SEC XBRL company facts ({rec.cik.nunique()} companies), SEC filing histories, Yahoo prices "
                    f"of {x.ticker.nunique()} listed stocks", "last_month": str(x["month"].max())}
    res.to_csv(out / "value_stocks_results.csv", index=False)
    flags.to_csv(out / "value_stocks_flags.csv", index=False)
    blow.to_csv(out / "value_stocks_blowups.csv", index=False)
    pd.DataFrame({k: v["net"] for k, v in books.items()}).to_csv(out / "value_stocks_returns.csv")
    (out / "VALUE_STOCKS_RESULTS.md").write_text(report(res, flags, blow, byflag, picks, info), encoding="utf-8")
    x[["month", "ticker", "cik", "mcap", "value", "trap", "quality", "fwd", "fwd12"] + FLAGS].to_parquet(
        SD.DATA / "panel.parquet")
    screen_snapshot(x, companies, names).to_parquet(SD.DATA / "screen.parquet")
    print(f"[value_stocks] wrote {out}", flush=True)
    return res


if __name__ == "__main__":
    main()
