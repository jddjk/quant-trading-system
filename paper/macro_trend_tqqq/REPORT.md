# Paper account: `macro_trend_tqqq`

Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 4 | **Fingerprint:** `cbebf301c9417c90`

**NAV: $99,547.03 (-0.45%)** | Cash $-10.76

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.5% | -31.7% | 2.1% | -5.39 | -5.20 | -0.5% | -70.00 |
| SPY | 5.4% | 8308.3% | 22.1% | 20.17 | nan | 0.0% | nan |
| QQQ | 6.3% | 16793.4% | 34.5% | 15.21 | nan | 0.0% | nan |
| 60/40 | 2.9% | 1030.8% | 11.6% | 21.05 | nan | 0.0% | nan |
| EW universe | 5.6% | 9559.1% | 22.5% | 20.64 | nan | 0.0% | nan |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 1228.350 | $81.05 | 100.0% |

## Orders queued for next open

none
