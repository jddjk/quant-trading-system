# Paper account: `macro_trend_tqqq`

Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 9 | **Fingerprint:** `cbebf301c9417c90`

**NAV: $99,102.18 (-0.90%)** | Cash $-7.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.9% | -24.7% | 3.6% | -6.61 | -7.46 | -0.9% | -27.54 |
| SPY | 6.1% | 547.2% | 19.4% | 9.61 | 125.69 | -0.5% | 1022.93 |
| QQQ | 5.8% | 487.8% | 28.2% | 6.42 | 22.21 | -1.3% | 375.85 |
| 60/40 | 3.3% | 174.0% | 10.7% | 9.30 | 90.55 | -0.4% | 411.40 |
| EW universe | 5.6% | 451.8% | 20.1% | 8.53 | 29.52 | -0.8% | 573.22 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 911.963 | $81.11 | 74.6% |
| TQQQ | 474.265 | $53.01 | 25.4% |

## Orders queued for next open

none
