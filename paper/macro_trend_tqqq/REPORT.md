# Paper account: `macro_trend_tqqq`

Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 11 | **Fingerprint:** `cbebf301c9417c90`

**NAV: $97,525.09 (-2.47%)** | Cash $-7.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.5% | -46.8% | 5.9% | -10.45 | -12.16 | -2.5% | -18.92 |
| SPY | 4.3% | 185.8% | 20.3% | 5.68 | 25.15 | -2.3% | 81.75 |
| QQQ | 3.9% | 160.4% | 27.2% | 3.96 | 18.32 | -2.7% | 59.62 |
| 60/40 | 1.8% | 54.9% | 12.2% | 4.43 | 15.16 | -1.9% | 29.32 |
| EW universe | 3.9% | 162.3% | 20.7% | 5.15 | 20.75 | -1.9% | 84.63 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 911.963 | $80.92 | 75.7% |
| TQQQ | 474.265 | $50.05 | 24.3% |

## Orders queued for next open

SHY 100.0%
