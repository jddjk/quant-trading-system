# Paper account: `macro_trend_tqqq`

Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 5 | **Fingerprint:** `cbebf301c9417c90`

**NAV: $99,571.60 (-0.43%)** | Cash $-10.76

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -23.7% | 2.2% | -4.85 | -3.90 | -0.5% | -52.32 |
| SPY | 5.0% | 2084.5% | 24.9% | 12.47 | nan | -0.4% | 5484.84 |
| QQQ | 4.9% | 1957.5% | 38.9% | 8.06 | nan | -1.3% | 1508.13 |
| 60/40 | 2.7% | 437.9% | 13.4% | 12.62 | nan | -0.2% | 2022.47 |
| EW universe | 4.7% | 1712.9% | 28.1% | 10.54 | nan | -0.8% | 2043.49 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 1228.350 | $81.07 | 100.0% |

## Orders queued for next open

none
