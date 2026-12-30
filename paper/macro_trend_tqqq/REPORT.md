# Paper account: `macro_trend_tqqq`

Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 8 | **Fingerprint:** `cbebf301c9417c90`

**NAV: $99,585.57 (-0.41%)** | Cash $-7.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -13.9% | 2.9% | -3.51 | -3.72 | -0.5% | -30.66 |
| SPY | 6.4% | 846.0% | 19.6% | 11.35 | 106.63 | -0.4% | 2226.09 |
| QQQ | 6.4% | 834.1% | 29.1% | 7.78 | 20.43 | -1.3% | 642.65 |
| 60/40 | 3.5% | 250.3% | 10.6% | 11.53 | 104.60 | -0.2% | 1155.88 |
| EW universe | 5.8% | 651.5% | 21.4% | 9.40 | 26.06 | -0.8% | 777.20 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 911.963 | $81.12 | 74.3% |
| TQQQ | 474.265 | $54.01 | 25.7% |

## Orders queued for next open

none
