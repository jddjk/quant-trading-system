"""Leveraged / inverse ETF catalog: underlying index ETF -> products (ticker, leverage, wrapper).

Leverage is the daily multiple (negative = inverse). Wrapper "ETN" = exchange-traded note: an unsecured bank IOU
(issuer credit / early-redemption risk). Korean investors need the leveraged-product course and deposit for all of
these; inverse products and ETNs are opt-in in the instrument policy (kr_retail_leveraged_all).
"""
from __future__ import annotations

CATALOG = {
    # underlying: (name, asset class, {product: (leverage, wrapper)})
    "QQQ": ("Nasdaq-100", "US equity", {"QLD": (2, "ETF"), "TQQQ": (3, "ETF"), "QID": (-2, "ETF"), "SQQQ": (-3, "ETF")}),
    "SPY": ("S&P 500", "US equity", {"SSO": (2, "ETF"), "UPRO": (3, "ETF"), "SPXL": (3, "ETF"), "SDS": (-2, "ETF"),
                                     "SPXU": (-3, "ETF"), "SPXS": (-3, "ETF")}),
    "DIA": ("Dow Jones 30", "US equity", {"DDM": (2, "ETF"), "UDOW": (3, "ETF"), "DXD": (-2, "ETF"), "SDOW": (-3, "ETF")}),
    "IWM": ("Russell 2000", "US equity", {"UWM": (2, "ETF"), "TNA": (3, "ETF"), "TWM": (-2, "ETF"), "TZA": (-3, "ETF")}),
    "SOXX": ("Semiconductors", "US sector", {"USD": (2, "ETF"), "SOXL": (3, "ETF"), "SOXS": (-3, "ETF")}),
    "XLK": ("Technology", "US sector", {"ROM": (2, "ETF"), "TECL": (3, "ETF"), "REW": (-2, "ETF"), "TECS": (-3, "ETF")}),
    "XLF": ("Financials", "US sector", {"UYG": (2, "ETF"), "FAS": (3, "ETF"), "SKF": (-2, "ETF"), "FAZ": (-3, "ETF")}),
    "XLV": ("Health care", "US sector", {"RXL": (2, "ETF"), "CURE": (3, "ETF")}),
    "XBI": ("Biotech", "US sector", {"LABU": (3, "ETF"), "LABD": (-3, "ETF")}),
    "XLE": ("Energy", "US sector", {"ERX": (2, "ETF"), "DIG": (2, "ETF"), "ERY": (-2, "ETF"), "DUG": (-2, "ETF")}),
    "XLI": ("Industrials", "US sector", {"UXI": (2, "ETF"), "DUSL": (3, "ETF")}),
    "XLU": ("Utilities", "US sector", {"UPW": (2, "ETF"), "UTSL": (3, "ETF")}),
    "ITB": ("Homebuilders", "US sector", {"NAIL": (3, "ETF")}),
    "IYR": ("Real estate (REITs)", "US sector", {"URE": (2, "ETF"), "DRN": (3, "ETF"), "SRS": (-2, "ETF"), "DRV": (-3, "ETF")}),
    "EEM": ("Emerging markets", "International", {"EET": (2, "ETF"), "EDC": (3, "ETF"), "EEV": (-2, "ETF"), "EDZ": (-3, "ETF")}),
    "FXI": ("China large caps", "International", {"XPP": (2, "ETF"), "YINN": (3, "ETF"), "FXP": (-2, "ETF"), "YANG": (-3, "ETF")}),
    "TLT": ("20+ year Treasuries", "Rates", {"UBT": (2, "ETF"), "TMF": (3, "ETF"), "TBT": (-2, "ETF"), "TMV": (-3, "ETF")}),
    "GLD": ("Gold", "Commodity", {"UGL": (2, "ETF"), "GLL": (-2, "ETF")}),
    "SLV": ("Silver", "Commodity", {"AGQ": (2, "ETF"), "ZSL": (-2, "ETF")}),
    "GDX": ("Gold miners", "US sector", {"NUGT": (2, "ETF"), "DUST": (-2, "ETF"), "GDXU": (3, "ETN"), "GDXD": (-3, "ETN")}),
    "USO": ("Crude oil (futures)", "Commodity", {"UCO": (2, "ETF"), "SCO": (-2, "ETF")}),
}

PRODUCTS = {p: dict(underlying=u, name=v[0], asset_class=v[1], leverage=lev, wrapper=w)
            for u, v in CATALOG.items() for p, (lev, w) in v[2].items()}
UNDERLYINGS = sorted(CATALOG)
