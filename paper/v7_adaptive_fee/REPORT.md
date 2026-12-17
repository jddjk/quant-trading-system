# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 27 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $99,030.92 (-0.97%)** | Cash $1,461.42

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.0% | -9.0% | 22.4% | -0.40 | -0.46 | -6.4% | -1.41 |
| SPY | -7.5% | -53.1% | 25.4% | -2.82 | -4.20 | -9.4% | -5.66 |
| QQQ | -5.9% | -44.8% | 38.4% | -1.38 | -2.28 | -11.9% | -3.78 |
| 60/40 | -4.4% | -35.4% | 13.9% | -3.06 | -4.80 | -5.3% | -6.73 |
| EW universe | -5.3% | -40.8% | 28.4% | -1.72 | -3.02 | -10.8% | -3.79 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.5%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 665.840 | $81.50 | 54.8% |
| TMO | 3.195 | $698.45 | 2.3% |
| NKE | 66.435 | $33.59 | 2.3% |
| JPM | 7.582 | $292.01 | 2.2% |
| ZS | 8.410 | $262.15 | 2.2% |
| REGN | 2.150 | $1,022.52 | 2.2% |
| BLK | 2.002 | $1,082.60 | 2.2% |
| GD | 5.994 | $358.98 | 2.2% |
| TJX | 15.315 | $139.82 | 2.2% |
| BAC | 46.939 | $44.78 | 2.1% |
| SO | 23.136 | $90.74 | 2.1% |
| DE | 3.463 | $604.01 | 2.1% |
| ON | 32.306 | $64.65 | 2.1% |
| HON | 9.656 | $215.94 | 2.1% |
| SBUX | 20.696 | $100.61 | 2.1% |
| CL | 22.087 | $94.25 | 2.1% |
| ABBV | 7.260 | $284.50 | 2.1% |
| DUK | 16.660 | $123.92 | 2.1% |
| UNP | 7.450 | $275.75 | 2.1% |
| VRTX | 3.868 | $516.94 | 2.0% |
| ISRG | 4.876 | $407.17 | 2.0% |
| GE | 3.006 | $320.20 | 1.0% |

## Orders queued for next open

none
