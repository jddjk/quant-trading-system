# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 30 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $100,103.53 (+0.10%)** | Cash $1,461.42

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.1% | 0.9% | 21.3% | 0.16 | 0.17 | -6.4% | 0.14 |
| SPY | -2.5% | -19.8% | 26.8% | -0.66 | -1.04 | -9.4% | -2.11 |
| QQQ | -0.0% | -0.2% | 39.1% | 0.18 | 0.31 | -11.9% | -0.02 |
| 60/40 | -1.7% | -13.8% | 14.5% | -0.89 | -1.46 | -5.3% | -2.62 |
| EW universe | 0.0% | 0.2% | 29.3% | 0.15 | 0.27 | -10.8% | 0.02 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.5%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 665.840 | $81.05 | 53.9% |
| ZS | 8.410 | $286.19 | 2.4% |
| JPM | 7.582 | $305.93 | 2.3% |
| TMO | 3.195 | $721.57 | 2.3% |
| ON | 32.306 | $71.07 | 2.3% |
| GD | 5.994 | $374.88 | 2.2% |
| BLK | 2.002 | $1,117.80 | 2.2% |
| HON | 9.656 | $229.60 | 2.2% |
| REGN | 2.150 | $1,029.86 | 2.2% |
| BAC | 46.939 | $46.90 | 2.2% |
| DE | 3.463 | $627.04 | 2.2% |
| NKE | 66.435 | $32.39 | 2.1% |
| SBUX | 20.696 | $103.44 | 2.1% |
| SO | 23.136 | $92.14 | 2.1% |
| UNP | 7.450 | $282.65 | 2.1% |
| ISRG | 4.876 | $429.90 | 2.1% |
| DUK | 16.660 | $125.64 | 2.1% |
| CL | 22.087 | $94.53 | 2.1% |
| TJX | 15.315 | $136.33 | 2.1% |
| ABBV | 7.260 | $287.33 | 2.1% |
| VRTX | 3.868 | $524.14 | 2.0% |
| GE | 3.006 | $349.22 | 1.0% |

## Orders queued for next open

none
