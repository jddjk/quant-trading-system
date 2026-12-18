# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 28 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $99,696.09 (-0.30%)** | Cash $1,461.42

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.3% | -2.8% | 22.1% | -0.03 | -0.04 | -6.4% | -0.44 |
| SPY | -4.5% | -34.7% | 27.2% | -1.39 | -2.22 | -9.4% | -3.70 |
| QQQ | -1.8% | -15.3% | 40.2% | -0.22 | -0.38 | -11.9% | -1.29 |
| 60/40 | -2.8% | -23.5% | 14.7% | -1.67 | -2.79 | -5.3% | -4.46 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.53 | -0.98 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 665.840 | $81.36 | 54.3% |
| ON | 32.306 | $70.80 | 2.3% |
| JPM | 7.582 | $300.90 | 2.3% |
| TMO | 3.195 | $712.05 | 2.3% |
| ZS | 8.410 | $268.91 | 2.3% |
| NKE | 66.435 | $34.01 | 2.3% |
| REGN | 2.150 | $1,023.72 | 2.2% |
| BLK | 2.002 | $1,093.04 | 2.2% |
| BAC | 46.939 | $46.11 | 2.2% |
| GD | 5.994 | $359.28 | 2.2% |
| HON | 9.656 | $221.11 | 2.1% |
| SBUX | 20.696 | $102.78 | 2.1% |
| TJX | 15.315 | $138.80 | 2.1% |
| DE | 3.463 | $613.52 | 2.1% |
| SO | 23.136 | $91.70 | 2.1% |
| DUK | 16.660 | $125.28 | 2.1% |
| CL | 22.087 | $94.25 | 2.1% |
| UNP | 7.450 | $278.78 | 2.1% |
| ABBV | 7.260 | $284.88 | 2.1% |
| VRTX | 3.868 | $528.35 | 2.1% |
| ISRG | 4.876 | $410.22 | 2.0% |
| GE | 3.006 | $331.85 | 1.0% |

## Orders queued for next open

none
