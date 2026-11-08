"""Tradable universe with theme/sector groups.

WARNING (hindsight bias): this list is chosen today. Names such as IONQ,
RKLB or PLTR are here *because* they became popular. Compare the strategy
with the equal-weight universe benchmark to separate model skill from
universe selection, and trust the forward paper-trading record most.
"""

THEMES: dict[str, list[str]] = {
    "big_tech": ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "NFLX", "TSLA", "ADBE", "CRM", "ORCL", "CSCO", "IBM"],
    "semis": ["NVDA", "AMD", "AVGO", "QCOM", "TXN", "INTC", "MU", "AMAT", "LRCX", "KLAC", "ADI", "MRVL",
              "NXPI", "MCHP", "TSM", "ASML", "ON"],
    "software_ai": ["NOW", "INTU", "PANW", "CRWD", "SNOW", "PLTR", "DDOG", "ZS", "FTNT", "SHOP", "UBER"],
    "quantum": ["IONQ", "RGTI", "QBTS"],
    "space_defense": ["RKLB", "ASTS", "LMT", "RTX", "NOC", "GD", "BA"],
    "consumer": ["COST", "WMT", "HD", "MCD", "SBUX", "NKE", "BKNG", "MELI", "LULU", "TJX"],
    "healthcare": ["UNH", "JNJ", "LLY", "ABBV", "MRK", "PFE", "AMGN", "GILD", "VRTX", "REGN", "ISRG", "TMO"],
    "defensive": ["KO", "PEP", "PG", "CL", "MDLZ", "NEE", "DUK", "SO", "T", "VZ"],
    "financials": ["JPM", "BAC", "GS", "MS", "V", "MA", "BRK-B", "AXP", "BLK"],
    "industrial_energy": ["XOM", "CVX", "COP", "CAT", "DE", "HON", "GE", "UNP", "ETN"],
}

TICKER_THEME: dict[str, str] = {t: g for g, ts in THEMES.items() for t in ts}
UNIVERSE: list[str] = sorted(TICKER_THEME)
