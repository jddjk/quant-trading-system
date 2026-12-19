# Paper account: `macro_trend_tqqq`

Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 3 | **Fingerprint:** `cbebf301c9417c90`

**NAV: $99,620.73 (-0.38%)** | Cash $-10.76

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -38.0% | 2.6% | 11.22 | nan | -0.4% | -100.32 |
| SPY | 4.5% | 25142.1% | 24.2% | 27.39 | nan | 0.0% | nan |
| QQQ | 6.1% | 173241.2% | 32.3% | 26.63 | nan | 0.0% | nan |
| 60/40 | 2.3% | 1713.4% | 12.4% | 32.31 | nan | 0.0% | nan |
| EW universe | 5.1% | 53905.1% | 16.8% | 45.63 | nan | 0.0% | nan |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 1228.350 | $81.11 | 100.0% |

## Orders queued for next open

none
