"""Data for the stock-level value research (qts.research.value_stocks): listed US stocks, their Yahoo prices,
and SEC EDGAR bulk files (XBRL company facts and filing histories).

    python -m qts.research.stock_data prices      # Yahoo daily prices of every listed US common stock
    python -m qts.research.stock_data sec         # SEC bulk files (needs SEC_USER_AGENT), then the panels

Everything lands in ~/QTS/data/stocks (QTS_STOCK_DATA overrides): several GB, never inside the repository.

Point in time: a fundamental number is usable from the day its filing was filed with the SEC ("filed" in the
XBRL facts), never from its fiscal period end. Prices are Yahoo's split-adjusted closes; market value uses the
share count reported in the filing times the split factor since then, so splits do not distort it.

Known bias (stated in the report): Yahoo has no prices for companies that are no longer listed, so the price
part covers stocks listed today. The SEC part has every filer, delisted or bankrupt included; it is used to
measure blow-ups (8-K item 1.03 bankruptcy, item 3.01 delisting notices, late-filing notices) without that bias.
"""
from __future__ import annotations

import io
import json
import os
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(os.environ.get("QTS_STOCK_DATA", Path.home() / "QTS" / "data" / "stocks"))
START = "2009-01-01"
NASDAQ_LISTS = {"nasdaq": "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt",
                "other": "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt"}
SEC_BULK = {"companyfacts": "https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip",
            "submissions": "https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip"}
SEC_TICKERS = "https://www.sec.gov/files/company_tickers_exchange.json"
EXCLUDE = (r"\b(warrants?|units?|rights?|preferred|preference|notes?|debentures?|etn|fund|subordinated|"
           r"depositary shares?,? (each )?representing|acquisition corp(oration)?)\b|%")


# --------------------------------------------------------------------------------------------- universe
def listed_symbols() -> pd.DataFrame:
    """Common stocks listed on US exchanges today (Nasdaq Trader symbol directory; no key needed)."""
    import requests
    rows = []
    for name, url in NASDAQ_LISTS.items():
        txt = requests.get(url, timeout=60).text
        df = pd.read_csv(io.StringIO(txt), sep="|", dtype=str).iloc[:-1]       # last line is a timestamp
        sym = df["Symbol"] if name == "nasdaq" else df["ACT Symbol"]
        ex = pd.Series("Q", index=df.index) if name == "nasdaq" else df["Exchange"]
        rows.append(pd.DataFrame({"symbol": sym, "name": df["Security Name"], "exchange": ex,
                                  "etf": df["ETF"], "test": df["Test Issue"]}))
    u = pd.concat(rows, ignore_index=True).dropna(subset=["symbol"])
    u = u[(u.etf == "N") & (u.test == "N") & ~u.symbol.str.contains(r"[\$\^]", regex=True)]
    u = u[~u.name.fillna("").str.lower().str.contains(EXCLUDE, regex=True)]
    u["yahoo"] = u.symbol.str.replace(".", "-", regex=False)
    return u.drop_duplicates("yahoo").reset_index(drop=True)


# --------------------------------------------------------------------------------------------- prices
def fetch_prices(chunk: int = 150, pause: float = 2.0, fresh: bool = False) -> None:
    """Daily split-adjusted close, total-return close, volume and split events, one parquet per chunk.
    Existing chunks are kept (resume after an interruption); fresh=True downloads everything again into a new
    folder and swaps it in only when done, so the old prices stay usable meanwhile."""
    import shutil
    import yfinance as yf
    final = DATA / "prices"
    out = DATA / "prices_new" if fresh else final
    out.mkdir(parents=True, exist_ok=True)
    u = listed_symbols()
    u.to_csv(DATA / "listed.csv", index=False)
    tick = sorted(u.yahoo)
    parts = [tick[i:i + chunk] for i in range(0, len(tick), chunk)]
    print(f"[stocks] {len(tick)} listed common stocks, {len(parts)} chunks -> {out}", flush=True)
    for k, part in enumerate(parts):
        f = out / f"chunk_{k:03d}.parquet"
        if f.exists():
            continue
        df = None
        for i in range(4):
            try:
                df = yf.download(part, start=START, auto_adjust=False, actions=True, progress=False,
                                 group_by="column", threads=True)
                if df is not None and len(df):
                    break
            except Exception as e:                                    # rate limit or network hiccup
                print(f"[stocks] chunk {k}: {e}", flush=True)
            time.sleep(30 * (i + 1))
        if df is None or not len(df):
            print(f"[stocks] chunk {k}: no data", flush=True)
            continue
        df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
        long = []
        for fld, name in (("Close", "close"), ("Adj Close", "adj"), ("Volume", "volume"),
                          ("Stock Splits", "split")):
            if fld not in df.columns.get_level_values(0):
                continue
            x = df[fld].reindex(columns=part)
            s = x.stack(future_stack=True).rename(name)
            long.append(s)
        p = pd.concat(long, axis=1).dropna(subset=["close"])
        p.index.names = ["date", "ticker"]
        p = p.reset_index()
        for c in ("close", "adj", "volume", "split"):
            if c in p:
                p[c] = p[c].astype("float32")
        p.to_parquet(f)
        print(f"[stocks] chunk {k + 1}/{len(parts)}: {p.ticker.nunique()} tickers, {len(p)} rows", flush=True)
        time.sleep(pause)
    if fresh:
        done = len(list(out.glob("chunk_*.parquet")))
        if done < 0.9 * len(parts):
            raise SystemExit(f"[stocks] only {done}/{len(parts)} chunks downloaded; kept the old prices")
        old = DATA / "prices_old"
        shutil.rmtree(old, ignore_errors=True)
        if final.exists():
            final.rename(old)
        out.rename(final)
        shutil.rmtree(old, ignore_errors=True)


def load_prices() -> pd.DataFrame:
    fs = sorted((DATA / "prices").glob("chunk_*.parquet"))
    out = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    out["ticker"] = out["ticker"].astype("category")
    return out


# --------------------------------------------------------------------------------------------- SEC
def _ua() -> str:
    from ..config import user_env
    ua = user_env("SEC_USER_AGENT")
    if "@" not in ua:
        raise SystemExit('SEC requires a contact in the User-Agent. Run once: setx SEC_USER_AGENT '
                         '"Your Name your@email.com" (docs/INTEL.md).')
    return ua


def _download(url: str, dest: Path, max_age_days: float = 30) -> Path:
    import requests
    if dest.exists() and time.time() - dest.stat().st_mtime < max_age_days * 86400:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    t0 = time.time()
    with requests.get(url, headers={"User-Agent": _ua(), "Accept-Encoding": "gzip, deflate"},
                      stream=True, timeout=120) as r:
        r.raise_for_status()
        n = 0
        with open(tmp, "wb") as fh:
            for b in r.iter_content(1 << 22):
                fh.write(b)
                n += len(b)
                if n % (1 << 28) < (1 << 22):
                    print(f"[sec] {dest.name}: {n / 1e9:.2f} GB", flush=True)
    tmp.replace(dest)
    print(f"[sec] {dest.name}: {n / 1e9:.2f} GB in {time.time() - t0:.0f}s", flush=True)
    return dest


def sec_tickers() -> pd.DataFrame:
    import requests
    p = DATA / "sec" / "company_tickers_exchange.json"
    if not p.exists() or time.time() - p.stat().st_mtime > 7 * 86400:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(requests.get(SEC_TICKERS, headers={"User-Agent": _ua()}, timeout=60).text)
    j = json.loads(p.read_text())
    df = pd.DataFrame(j["data"], columns=j["fields"])
    df["yahoo"] = df.ticker.str.replace(".", "-", regex=False)
    return df


# XBRL concepts used, in order of preference for each item (us-gaap unless noted)
CONCEPTS = {
    "revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
                "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet"],
    "gross_profit": ["GrossProfit"],
    "op_income": ["OperatingIncomeLoss"],
    "pretax": ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
               "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
               "IncomeLossFromContinuingOperationsBeforeIncomeTaxesDomestic"],
    "net_income": ["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"],
    "interest": ["InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt"],
    "cfo": ["NetCashProvidedByUsedInOperatingActivities",
            "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
    "dna": ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "Depreciation"],
    "assets": ["Assets"],
    "cur_assets": ["AssetsCurrent"],
    "cur_liab": ["LiabilitiesCurrent"],
    "liabilities": ["Liabilities"],
    "equity": ["StockholdersEquity",
               "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue",
             "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "Cash"],
    "lt_debt": ["LongTermDebtNoncurrent", "LongTermDebt", "LongTermDebtAndCapitalLeaseObligations"],
    "st_debt": ["LongTermDebtCurrent", "DebtCurrent", "ShortTermBorrowings"],
    "retained": ["RetainedEarningsAccumulatedDeficit"],
    "receivables": ["AccountsReceivableNetCurrent"],
    "ppe": ["PropertyPlantAndEquipmentNet"],
    "sga": ["SellingGeneralAndAdministrativeExpense"],
    "shares": ["dei:EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding"],
    "float": ["dei:EntityPublicFloat"],
    "shares_wavg": ["WeightedAverageNumberOfDilutedSharesOutstanding",
                    "WeightedAverageNumberOfSharesOutstandingBasic"],
}
FLOWS = {"revenue", "gross_profit", "op_income", "pretax", "net_income", "interest", "cfo", "capex", "dna", "sga",
         "shares_wavg"}


def _facts_rows(j: dict) -> list[tuple]:
    """(item, end, start, filed, form, val) of one company: annual flows (10-K, 330-400 day periods) and
    balance-sheet / share-count instants (10-K and 10-Q). Each period keeps its first-filed value (what was
    known then, before any restatement); when a company switched concepts (revenue tags changed in 2018) the
    preferred concept wins per period. Share counts of several classes filed together are summed."""
    from datetime import date
    out = []
    facts = j.get("facts", {})
    for item, names in CONCEPTS.items():
        flow = item in FLOWS
        got: dict = {}
        for name in names:
            tax, _, concept = name.rpartition(":")
            node = facts.get(tax or "us-gaap", {}).get(concept)
            if not node:
                continue
            cand: dict = {}
            for unit, vals in node.get("units", {}).items():
                if unit not in ("USD", "shares"):
                    continue
                for v in vals:
                    form, end, start, filed = v.get("form", ""), v.get("end"), v.get("start"), v.get("filed")
                    if not form.startswith(("10-K", "10-Q")) or not end or not filed:
                        continue
                    if flow:
                        if not start or not form.startswith("10-K"):
                            continue
                        days = (date.fromisoformat(end) - date.fromisoformat(start)).days
                        if not 330 <= days <= 400:
                            continue
                    elif start:
                        continue
                    key = (end, start or "")
                    if item == "shares":                     # classes filed together: sum
                        k2 = (end, filed)
                        cand.setdefault(k2, [form[:4], 0.0])
                        cand[k2][1] += float(v["val"])
                        continue
                    old = cand.get(key)
                    if old is None or filed < old[0]:
                        cand[key] = (filed, form[:4], float(v["val"]))
            if item == "shares":
                first: dict = {}
                for (end, filed), (form, val) in cand.items():
                    if end not in first or filed < first[end][0]:
                        first[end] = (filed, form, val)
                cand = {(end, ""): x for end, x in first.items()}
            for key, x in cand.items():
                got.setdefault(key, x)
        for (end, start), (filed, form, val) in got.items():
            out.append((item, end, start or None, filed, form, val))
    return out


def build_facts(path: Path | None = None) -> pd.DataFrame:
    """Long table of point-in-time facts for every US-GAAP filer (delisted companies included)."""
    path = path or _download(SEC_BULK["companyfacts"], DATA / "sec" / "companyfacts.zip")
    rows, names = [], {}
    t0 = time.time()
    with zipfile.ZipFile(path) as z:
        files = [n for n in z.namelist() if n.endswith(".json")]
        for i, n in enumerate(files):
            try:
                j = json.loads(z.read(n))
            except Exception:
                continue
            if "us-gaap" not in j.get("facts", {}):
                continue
            cik = int(j.get("cik", 0))
            names[cik] = j.get("entityName", "")
            for r in _facts_rows(j):
                rows.append((cik,) + r)
            if i % 2000 == 0:
                print(f"[sec] facts {i}/{len(files)} ({time.time() - t0:.0f}s, {len(rows) / 1e6:.1f}M rows)",
                      flush=True)
    f = pd.DataFrame(rows, columns=["cik", "item", "end", "start", "filed", "form", "val"])
    for c in ("end", "start", "filed"):
        f[c] = pd.to_datetime(f[c], errors="coerce")
    f["item"] = f["item"].astype("category")
    f["form"] = f["form"].astype("category")
    f["cik"] = f["cik"].astype("int32")
    f.to_parquet(DATA / "sec" / "facts.parquet")
    pd.Series(names, name="name").rename_axis("cik").to_frame().to_parquet(DATA / "sec" / "names.parquet")
    print(f"[sec] facts: {len(f)} rows, {f.cik.nunique()} companies", flush=True)
    return f


EVENT_ITEMS = {"1.03": "bankruptcy", "3.01": "delisting_notice", "4.02": "restatement"}
MERGER_ITEMS = ("2.01", "5.01")            # completion of an acquisition / change in control: 3.01 is the merger
EVENT_FORMS = {"NT 10-K": "late_10k", "NT 10-Q": "late_10q", "15-12B": "deregistered",
               "15-12G": "deregistered", "25-NSE": "delisted"}


def events_from_filings(cik: int, forms, dates, items) -> list[tuple]:
    rows = []
    for f, d, it in zip(forms, dates, items):
        if f in EVENT_FORMS:
            rows.append((cik, d, EVENT_FORMS[f]))
        elif f.startswith("8-K") and it:
            codes = [c.strip() for c in str(it).split(",")]
            for code, ev in EVENT_ITEMS.items():
                if code in codes and not (code == "3.01" and any(m in codes for m in MERGER_ITEMS)):
                    rows.append((cik, d, ev))
    return rows


def build_events(path: Path | None = None) -> pd.DataFrame:
    """Distress events per company from the full filing history (8-K items and form types), plus SIC codes
    and the date of each company's last 10-K/10-Q."""
    path = path or _download(SEC_BULK["submissions"], DATA / "sec" / "submissions.zip")
    rows, last, sic = [], {}, {}
    t0 = time.time()
    with zipfile.ZipFile(path) as z:
        files = [n for n in z.namelist() if n.endswith(".json")]
        for i, n in enumerate(files):
            try:
                j = json.loads(z.read(n))
            except Exception:
                continue
            main_file = "filings" in j
            rec = j["filings"].get("recent", {}) if main_file else j   # extra files hold the table at the top
            try:
                cik = int(j.get("cik") or n[3:13])
            except ValueError:
                continue
            if main_file and j.get("sic"):
                try:
                    sic[cik] = int(j["sic"])
                except ValueError:
                    pass
            forms = rec.get("form", [])
            dates = rec.get("filingDate", [])
            items = rec.get("items", [""] * len(forms))
            for f, d in zip(forms, dates):
                if d and f.startswith(("10-K", "10-Q")) and (cik not in last or d > last[cik]):
                    last[cik] = d
            rows += events_from_filings(cik, forms, dates, items)
            if i % 20000 == 0:
                print(f"[sec] submissions {i}/{len(files)} ({time.time() - t0:.0f}s)", flush=True)
    ev = pd.DataFrame(rows, columns=["cik", "date", "event"]).drop_duplicates()
    ev["date"] = pd.to_datetime(ev["date"], errors="coerce")
    ev.to_parquet(DATA / "sec" / "events.parquet")
    co = pd.DataFrame({"sic": pd.Series(sic, dtype="float"),
                       "last_periodic": pd.to_datetime(pd.Series(last))}).rename_axis("cik")
    co.to_parquet(DATA / "sec" / "companies.parquet")
    print(f"[sec] events: {len(ev)} rows; {ev.event.value_counts().to_dict()}", flush=True)
    return ev


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["prices", "sec", "all"])
    a = ap.parse_args(argv)
    if a.what in ("prices", "all"):
        fetch_prices()
    if a.what in ("sec", "all"):
        sec_tickers().to_csv(DATA / "sec" / "tickers.csv", index=False)
        build_facts()
        build_events()


if __name__ == "__main__":
    main()
