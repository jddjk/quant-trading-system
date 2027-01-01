# Paper account: `macro_trend_tqqq`

Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 10 | **Fingerprint:** `cbebf301c9417c90`

**NAV: $98,574.29 (-1.43%)** | Cash $-7.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.4% | -33.1% | 4.0% | -8.82 | -10.40 | -1.4% | -23.22 |
| SPY | 5.1% | 307.8% | 20.1% | 6.95 | 27.47 | -1.4% | 214.54 |
| QQQ | 5.0% | 290.6% | 27.5% | 5.04 | 20.82 | -1.6% | 176.48 |
| 60/40 | 2.7% | 110.2% | 11.2% | 6.51 | 24.54 | -1.0% | 114.14 |
| EW universe | 4.8% | 275.2% | 20.6% | 6.42 | 23.53 | -1.0% | 272.83 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 911.963 | $81.15 | 75.1% |
| TQQQ | 474.265 | $51.82 | 24.9% |

## Orders queued for next open

none
