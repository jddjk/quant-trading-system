"""Instrument policy: which products an account may BUY.

Encodes the user's constraints for a Korean retail account without the leveraged/inverse-product
education and deposit requirement:

  allowed  : individual common stocks (incl. ADRs) from the strategy universe
             2x / 3x *index* leveraged ETFs from qts/letf.py, only if `allow_leveraged_index=True`
             plain (1x) cash/bond ETFs such as SHY, only if `allow_plain_etf=True`
  blocked  : inverse products (leverage < 0), single-stock leveraged products, ETNs, warrants,
             preferred shares, anything not on the allowlist, and stocks under an active exchange
             warning (investment warning/risk, liquidation trading, overheated)

Two layers: (1) an allowlist built from this project's universe (never buys anything unknown);
(2) when the broker provides instrument metadata (Toss `GET /api/v1/stocks`), it is checked too, so a
symbol that the broker reports as inverse / ETN / single-stock leveraged is refused even if listed.
SELL orders are never blocked: you must always be able to exit.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..letf import LETF_LEVERAGE
from ..universe import UNIVERSE

PLAIN_ETFS = {"SHY", "IEF", "TLT", "LQD", "SPY", "QQQ"}
BLOCKING_WARNINGS = {"LIQUIDATION_TRADING", "OVERHEATED", "INVESTMENT_WARNING", "INVESTMENT_RISK"}
STOCK_TYPES = {"STOCK", "FOREIGN_STOCK", "DEPOSITARY_RECEIPT"}
ETF_TYPES = {"ETF", "FOREIGN_ETF"}


@dataclass(frozen=True)
class InstrumentPolicy:
    name: str = "kr_retail_basic"
    allow_leveraged_index: bool = False   # 2x/3x index ETFs (QLD, TQQQ, SSO, UPRO, SOXL...)
    allow_plain_etf: bool = False         # 1x ETFs like SHY; if False the strategy's T-bill sleeve stays in cash
    allow_catalog: bool = False           # the leveraged-ETF screener catalog (qts/letf_screen/catalog.py)
    allow_inverse: bool = False           # inverse products from that catalog (needs the Korean course + deposit)
    allow_etn: bool = False               # ETNs from that catalog (issuer credit risk)

    def classify(self, symbol: str) -> str:
        if symbol in LETF_LEVERAGE:
            return f"leveraged_index_{LETF_LEVERAGE[symbol]}x"
        if symbol in PLAIN_ETFS:
            return "plain_etf"
        from ..letf_screen.catalog import PRODUCTS
        if symbol in PRODUCTS:
            return f"catalog_{PRODUCTS[symbol]['leverage']}x_{PRODUCTS[symbol]['wrapper']}"
        if symbol in UNIVERSE:
            return "stock"
        return "unknown"

    def check_buy(self, symbol: str, meta: dict | None = None, warnings: list | None = None) -> tuple[bool, str]:
        """Return (allowed, reason). `meta` = broker instrument info (Toss StockInfo fields), optional."""
        kind = self.classify(symbol)
        if kind == "unknown":
            return False, "not on the allowlist (unknown instrument)"
        if kind.startswith("leveraged_index") and not self.allow_leveraged_index:
            return False, "leveraged ETF disabled by policy"
        if kind == "plain_etf" and not self.allow_plain_etf:
            return False, "plain ETFs disabled by policy (kept as cash)"
        if kind.startswith("catalog_"):
            from ..letf_screen.catalog import PRODUCTS
            pm = PRODUCTS[symbol]
            if not self.allow_catalog:
                return False, "screener catalog product disabled by policy"
            if pm["leverage"] < 0 and not self.allow_inverse:
                return False, "inverse product not permitted by policy"
            if pm["wrapper"] == "ETN" and not self.allow_etn:
                return False, "ETN not permitted by policy"
            if meta:
                lev = meta.get("leverageFactor")
                if lev not in (None, "") and abs(float(lev)) != abs(pm["leverage"]):
                    return False, f"broker reports leverage {lev}, catalog says {pm['leverage']}"
                if meta.get("status") not in (None, "ACTIVE"):
                    return False, f"instrument status {meta.get('status')}"
            active = {w.get("warningType") for w in (warnings or [])}
            if active & BLOCKING_WARNINGS:
                return False, f"exchange warning: {', '.join(sorted(active & BLOCKING_WARNINGS))}"
            return True, kind
        if meta:
            st = meta.get("securityType")
            lev = meta.get("leverageFactor")
            levf = float(lev) if lev not in (None, "") else None
            if meta.get("status") not in (None, "ACTIVE"):
                return False, f"instrument status {meta.get('status')}"
            if st in ("ETN", "STOCK_WARRANTS"):
                return False, f"{st} not permitted"
            if levf is not None and levf < 0:
                return False, "inverse product not permitted"
            if kind == "stock":
                if st not in STOCK_TYPES:
                    return False, f"broker reports {st}, expected a stock"
                if meta.get("isCommonShare") is False:
                    return False, "preferred / non-common share"
                if levf not in (None, 1.0):
                    return False, "broker reports a leveraged product (single-stock leverage not permitted)"
            if kind.startswith("leveraged_index"):
                if st not in ETF_TYPES or levf not in (2.0, 3.0):
                    return False, f"broker metadata mismatch for leveraged index ETF ({st}, {lev})"
            if kind == "plain_etf" and (st not in ETF_TYPES or levf not in (None, 1.0)):
                return False, f"broker metadata mismatch for plain ETF ({st}, {lev})"
        active = {w.get("warningType") for w in (warnings or [])}
        if active & BLOCKING_WARNINGS:
            return False, f"exchange warning: {', '.join(sorted(active & BLOCKING_WARNINGS))}"
        return True, kind

    def summary(self) -> str:
        parts = ["individual common stocks / ADRs"]
        if self.allow_leveraged_index:
            parts.append("2x/3x index ETFs")
        if self.allow_plain_etf:
            parts.append("plain bond/index ETFs")
        if self.allow_catalog:
            parts.append("screener-catalog 2x/3x ETFs" + (" incl. inverse" if self.allow_inverse else "")
                         + (" and ETNs" if self.allow_etn else ""))
            return f"policy '{self.name}': may buy {', '.join(parts)}; never single-stock leveraged or warned stocks"
        return (f"policy '{self.name}': may buy {', '.join(parts)}; never inverse, single-stock leveraged, "
                f"ETN, warrants or warned stocks")


POLICIES = {
    "kr_retail_basic": InstrumentPolicy(),
    "kr_retail_basic_with_shy": InstrumentPolicy(name="kr_retail_basic_with_shy", allow_plain_etf=True),
    "kr_retail_leveraged_index": InstrumentPolicy(name="kr_retail_leveraged_index", allow_leveraged_index=True,
                                                  allow_plain_etf=True),
    "kr_retail_leveraged_all": InstrumentPolicy(name="kr_retail_leveraged_all", allow_leveraged_index=True,
                                                allow_plain_etf=True, allow_catalog=True, allow_inverse=True,
                                                allow_etn=True),
}
