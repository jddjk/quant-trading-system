# Leveraged / inverse ETF screener

Ranks all 68 catalogued 2x / 3x / inverse ETFs (21 underlying indices: Nasdaq-100, S&P 500, Dow, Russell 2000,
semis, tech, financials, health care, biotech, energy, industrials, utilities, homebuilders, REITs, emerging
markets, China, 20y Treasuries, gold, silver, gold miners, crude oil), and gives bear / base / bull target prices
with how long the current trend is likely to last. `python -m qts letf`, dashboard tab "Leveraged ETF screener".
Code: `qts/letf_screen/`. Walk-forward test: `python -m qts letf --validate` (results in `reports/letf_screen/`).

## Method

1. **Trend state** of each index: up while it closes above its 200-day average, down while below.
2. **Matched history**: every past day since 1998, across all 21 indices (moves scaled by each index's own
   volatility), with the same trend direction, a similar trend age (0-1, 1-3, 3-6, 6-12, 12+ months) and the same
   macro regime (growth / inflation quadrant from jobless claims, credit spreads, the yield curve, financial
   conditions, CPI and breakevens, with publication delays).
3. **How far / how long**: in those situations, the further move to the trend's peak (uptrend) or trough
   (downtrend) before it ended, and the days it took. Base = median, bull = 75th percentile.
4. **Bear case** = the trend breaks: the index falls back to its 200-day average (the exit price). For products
   betting against the current trend, the cases swap.
5. **Leveraged / inverse conversion**: exact daily-reset formula with volatility decay, financing and fees:
   `L x index log return - L(L-1)/2 x vol^2 x t - (L-1) x T-bill x t - fees x t`.
6. **One-month outlook**: average return and chance of a gain over the next 21 trading days in the matched
   history, after decay. Score = that expected return per unit of the product's own volatility.
7. **Shortlist**: trend-aligned LONG products with a positive expected month, least volatile index first (5).

## Walk-forward test (monthly 2008-2026, only data available at each date)

Skill of the ranking:
* rank correlation between score and next month's return: **0.13, t = 4.3** over 226 months (real ordering skill,
  mostly from identifying products to avoid);
* the bear..bull one-month range (25th..75th percentile) contained the realised return **49.6%** of the time
  (50% expected): the ranges are honestly calibrated.

Monthly equal-weight portfolios, before trading costs:

| | Return/yr | Sharpe | Worst fall | Months up |
|---|---|---|---|---|
| **Shortlist rule: 5 lowest-volatility trend-aligned long products** | **18.3%** | **0.68** | -53% | 62% |
| Best 2 broad-index long products | 16.0-17.3% | 0.58-0.63 | -53% | 55% |
| Top 5 long, 2x only | 13.7-14.4% | 0.56 | -58% | 58% |
| All trend-aligned long products | 14.5% | 0.56 | -64% | 61% |
| Top 5 by score (long only) | 5.0% | 0.33 | -80% | 55% |
| Top 5 by score incl. inverse | 1.1% | 0.22 | -73% | 55% |
| **Top 5 inverse products in confirmed downtrends** | **-13.6%** | -0.42 | **-95%** | **14%** |
| QQQ buy & hold | 16.4% | 0.91 | -45% | 63% |
| TQQQ buy & hold | 30.6% | 0.76 | -90% | 61% |

* **Inverse ETFs lose even in downtrends** (86% of months): bear markets have sharp rallies and daily reset turns
  them into losses. They are ranked and given targets, but never shortlisted.
* **Picking the highest expected returns did poorly**; the matched history gives all indices in the same state the
  same expected move, so differences at the top are mostly noise. What worked: avoid counter-trend and inverse
  products, and prefer the least volatile indices (decay grows with volatility squared).
* The shortlist rule and the volatility-adjusted score were chosen after seeing the first test (disclosed). For
  trading, `macro_trend_tqqq` (TQQQ, daily, volatility sizing: 22-28%/yr) remains the stronger leveraged-ETF strategy;
  use the screener for choosing and sizing ideas, and for its target ranges.

## Reading the targets

* **base / bull**: price if the index makes a typical / strong further move in its trend direction before the trend
  ends, reached in about `days_base` / `days_bull` trading days. These are peaks of past trends, so optimistic: a
  trend follower exits after the peak, near the trend-break price.
* **bear**: price if the trend breaks now (index back at its 200-day average): also the exit level.
* **trend_alive_1m / 3m**: share of similar past trends still alive after one / three months.
* Inverse products and ETNs (GDXU, GDXD) need the policy `kr_retail_leveraged_all` and, in Korea, the leveraged-
  product course and deposit. ETNs carry issuer credit risk.
