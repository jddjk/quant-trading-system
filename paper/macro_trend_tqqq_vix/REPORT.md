# Paper account: `macro_trend_tqqq_vix`

Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from this account's start date. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-28 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 3 | **Fingerprint:** `35e31e8c38b68a9e`

**NAV: $99,190.22 (-0.81%)** | Cash $-13.33

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.8% | -64.1% | 3.6% | -24.82 | -24.82 | -0.8% | -79.16 |
| SPY | -1.2% | -78.6% | 6.6% | -21.55 | -21.55 | -1.2% | -64.68 |
| QQQ | -1.3% | -81.5% | 1.9% | -65.88 | -65.88 | -1.3% | -61.22 |
| 60/40 | -0.8% | -64.0% | 2.8% | -30.58 | -30.58 | -0.8% | -79.23 |
| EW universe | -0.8% | -65.8% | 5.3% | -18.63 | -18.63 | -0.8% | -77.62 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 899.876 | $81.15 | 73.6% |
| TQQQ | 505.184 | $51.82 | 26.4% |

## Orders queued for next open

none
