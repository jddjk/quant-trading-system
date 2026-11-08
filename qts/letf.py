"""Leveraged ETF universe for the high-risk tiers, organised by theme.

Each theme lists available daily-reset products by leverage factor. Strategies pick, per theme,
the liquid product closest to their target leverage and scale its weight so the theme's
*exposure* equals the target (e.g. a 3x fund at 2/3 weight = 2x exposure).
Kept out of qts.config on purpose: adding products here never changes existing strategies.
"""
LETF_THEMES: dict[str, dict[int, str]] = {
    "nasdaq100": {2: "QLD", 3: "TQQQ"},
    "sp500": {2: "SSO", 3: "UPRO"},
    "semis": {2: "USD", 3: "SOXL"},
    "tech": {2: "ROM", 3: "TECL"},
    "small_caps": {2: "UWM", 3: "TNA"},
    "financials": {2: "UYG", 3: "FAS"},
    "healthcare": {2: "RXL", 3: "CURE"},
    "biotech": {2: "BIB", 3: "LABU"},
    "industrials": {2: "UXI", 3: "DUSL"},
    "real_estate": {2: "URE", 3: "DRN"},
    "homebuilders": {3: "NAIL"},
    "gold": {2: "UGL"},
    "long_treasuries": {2: "UBT", 3: "TMF"},
}
LETF_LEVERAGE = {t: L for th in LETF_THEMES.values() for L, t in th.items()}
LETF_THEME_OF = {t: name for name, th in LETF_THEMES.items() for t in th.values()}
LETF_TICKERS = sorted(LETF_LEVERAGE)
