# Paper account: `macro_trend_tqqq_vix`

Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from this account's start date. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-28 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 4 | **Fingerprint:** `35e31e8c38b68a9e`

**NAV: $98,089.07 (-1.91%)** | Cash $-13.33

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.9% | -80.2% | 6.9% | -29.41 | -29.41 | -1.9% | -41.98 |
| SPY | -2.1% | -82.5% | 5.2% | -29.32 | -29.32 | -2.1% | -40.17 |
| QQQ | -2.4% | -86.8% | 3.9% | -88.67 | -88.67 | -2.4% | -36.47 |
| 60/40 | -1.7% | -76.7% | 5.1% | -39.73 | -39.73 | -1.7% | -44.64 |
| EW universe | -1.8% | -77.5% | 6.0% | -27.22 | -27.22 | -1.8% | -44.02 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 899.876 | $80.92 | 74.2% |
| TQQQ | 505.184 | $50.05 | 25.8% |

## Orders queued for next open

SHY 100.0%
