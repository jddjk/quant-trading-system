"""What the global-macro study fetches.

FRED series carry a publication lag in calendar days, counted from the observation date FRED stamps on the
value (monthly data are stamped on the 1st of the month, quarterly on the 1st of the quarter). The value is
used only from date + lag on. Lags are conservative (the late end of the usual release schedule); revisions are
not modelled (no ALFRED vintages), so a small look-ahead from revisions remains.
Yahoo series are market closes, known at the close of the same day.
"""
from __future__ import annotations

# FRED id -> (group, lag days, description)
FRED: dict[str, tuple[str, int, str]] = {
    # US rates and curve (daily, published next business day)
    "DGS3MO": ("rates_us", 1, "3m Treasury"),
    "DGS2": ("rates_us", 1, "2y Treasury"),
    "DGS10": ("rates_us", 1, "10y Treasury"),
    "DGS30": ("rates_us", 1, "30y Treasury"),
    "T10Y3M": ("rates_us", 1, "10y-3m curve"),
    "T10Y2Y": ("rates_us", 1, "10y-2y curve"),
    "DFII10": ("rates_us", 1, "10y real yield (TIPS)"),
    "T10YIE": ("inflation", 1, "10y breakeven inflation"),
    "T5YIFR": ("inflation", 1, "5y5y forward inflation"),
    "DFF": ("rates_us", 1, "fed funds"),
    # credit
    "BAA10Y": ("credit", 1, "Baa - 10y spread"),
    "AAA10Y": ("credit", 1, "Aaa - 10y spread"),
    # liquidity
    "WALCL": ("liquidity", 2, "Fed total assets (weekly, Wed)"),
    "WTREGEN": ("liquidity", 2, "Treasury General Account"),
    "RRPONTSYD": ("liquidity", 1, "overnight reverse repo"),
    "M2SL": ("liquidity", 55, "M2"),
    "BOGMBASE": ("liquidity", 55, "monetary base"),
    "NFCI": ("liquidity", 5, "Chicago Fed financial conditions"),
    "ANFCI": ("liquidity", 5, "adjusted NFCI"),
    "STLFSI4": ("liquidity", 7, "St. Louis Fed financial stress"),
    # other countries' rates (OECD monthly averages)
    "IRLTLT01JPM156N": ("rates_global", 45, "Japan 10y"),
    "IR3TIB01JPM156N": ("rates_global", 45, "Japan 3m interbank"),
    "IRLTLT01DEM156N": ("rates_global", 45, "Germany 10y"),
    "IR3TIB01DEM156N": ("rates_global", 45, "Germany 3m"),
    "IRLTLT01GBM156N": ("rates_global", 45, "UK 10y"),
    "IRLTLT01KRM156N": ("rates_global", 45, "Korea 10y"),
    "IR3TIB01KRM156N": ("rates_global", 45, "Korea 3m"),
    "IR3TIB01CNM156N": ("rates_global", 45, "China 3m"),
    # valuation (Buffett indicator inputs; extended daily with the S&P 500 in signals.py)
    "NCBEILQ027S": ("valuation", 165, "market value of US corporate equities (Z.1, quarterly)"),
    "GDP": ("valuation", 120, "nominal GDP (quarterly)"),
    # leading / activity
    "CFNAI": ("leading", 55, "Chicago Fed national activity"),
    "PERMIT": ("leading", 50, "building permits"),
    "ICSA": ("leading", 5, "initial jobless claims (weekly)"),
    "UMCSENT": ("leading", 31, "Michigan consumer sentiment"),
    "USALOLITOAASTSAM": ("leading", 70, "OECD composite leading indicator, US"),
    "GACDFSA066MSFRBPHI": ("leading", 21, "Philadelphia Fed manufacturing, current activity"),
    "XTEXVA01KRM667S": ("leading", 75, "Korea exports (global cycle)"),
    "XTEXVA01CNM667S": ("leading", 75, "China exports"),
    "XTEXVA01JPM667S": ("leading", 75, "Japan exports"),
    "SAHMREALTIME": ("leading", 37, "Sahm rule (real time)"),
    "HOUST": ("leading", 50, "housing starts"),
    # inflation and labour
    "CPIAUCSL": ("inflation", 45, "CPI"),
    "CPILFESL": ("inflation", 45, "core CPI"),
    "PPIACO": ("inflation", 45, "PPI all commodities"),
    "UNRATE": ("labour", 37, "unemployment rate"),
    "PAYEMS": ("labour", 37, "payrolls"),
}

# Yahoo symbol -> (group, description)
MARKET: dict[str, tuple[str, str]] = {
    "USDJPY=X": ("fx_carry", "USD/JPY"), "AUDJPY=X": ("fx_carry", "AUD/JPY (classic carry pair)"),
    "EURJPY=X": ("fx_carry", "EUR/JPY"), "MXNJPY=X": ("fx_carry", "MXN/JPY (high-yield carry)"),
    "USDKRW=X": ("fx_carry", "USD/KRW"), "USDCNY=X": ("fx_carry", "USD/CNY"), "EURUSD=X": ("fx_carry", "EUR/USD"),
    "DX-Y.NYB": ("fx_carry", "dollar index"),
    "^IRX": ("rates_us", "13w T-bill"), "^TNX": ("rates_us", "10y yield (CBOE)"),
    "CL=F": ("commodities", "WTI crude"), "GC=F": ("commodities", "gold"), "HG=F": ("commodities", "copper"),
    "SI=F": ("commodities", "silver"), "NG=F": ("commodities", "natural gas"),
    "^SPX": ("equity_global", "S&P 500"), "^N225": ("equity_global", "Nikkei 225"),
    "^GDAXI": ("equity_global", "DAX"), "^FTSE": ("equity_global", "FTSE 100"), "^KS11": ("equity_global", "KOSPI"),
    "000001.SS": ("equity_global", "Shanghai composite"), "^HSI": ("equity_global", "Hang Seng"),
    "^VIX": ("vol", "VIX"), "^VIX3M": ("vol", "3m VIX"), "^VVIX": ("vol", "vol of VIX"),
    "^MOVE": ("vol", "Treasury vol (MOVE)"), "^SKEW": ("vol", "CBOE SKEW"), "^VXN": ("vol", "Nasdaq-100 VIX"),
    "^OVX": ("vol", "oil VIX"), "BTC-USD": ("liquidity", "bitcoin (risk liquidity)"),
    "^PUT": ("options", "CBOE S&P 500 PutWrite index"),
}

# Tradable 1x US ETFs (available to Korean retail investors at Toss). Cash = SHY.
ASSETS: dict[str, str] = {
    "SPY": "equity_us", "QQQ": "equity_us", "IWM": "equity_us",
    "XLK": "sector", "XLF": "sector", "XLE": "sector", "XLV": "sector", "XLU": "sector", "XLP": "sector",
    "XLI": "sector", "XLB": "sector", "XLY": "sector", "VNQ": "sector",
    "EFA": "equity_intl", "EEM": "equity_intl", "EWJ": "equity_intl", "EWY": "equity_intl", "FXI": "equity_intl",
    "EWG": "equity_intl",
    "TLT": "bonds", "IEF": "bonds", "SHY": "bonds", "TIP": "bonds",
    "LQD": "credit", "HYG": "credit", "EMB": "credit",
    "GLD": "commodity", "SLV": "commodity", "DBC": "commodity", "USO": "commodity",
    "UUP": "fx", "FXY": "fx",
}
CASH = "SHY"
