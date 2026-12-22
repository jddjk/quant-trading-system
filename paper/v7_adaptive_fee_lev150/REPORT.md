# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 30 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $96,734.63 (-3.27%)** | Cash $1,409.30

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.3% | -25.1% | 22.7% | -1.13 | -1.59 | -10.5% | -2.39 |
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
| SHY | 643.436 | $81.05 | 53.9% |
| ZS | 8.127 | $286.19 | 2.4% |
| JPM | 7.329 | $305.93 | 2.3% |
| TMO | 3.088 | $721.57 | 2.3% |
| ON | 31.218 | $71.07 | 2.3% |
| GD | 5.792 | $374.88 | 2.2% |
| BLK | 1.935 | $1,117.80 | 2.2% |
| HON | 9.330 | $229.60 | 2.2% |
| REGN | 2.078 | $1,029.86 | 2.2% |
| BAC | 45.320 | $46.90 | 2.2% |
| DE | 3.347 | $627.04 | 2.2% |
| NKE | 64.199 | $32.39 | 2.1% |
| SBUX | 19.999 | $103.44 | 2.1% |
| SO | 22.353 | $92.14 | 2.1% |
| UNP | 7.198 | $282.65 | 2.1% |
| ISRG | 4.724 | $429.90 | 2.1% |
| DUK | 16.097 | $125.64 | 2.1% |
| CL | 21.340 | $94.53 | 2.1% |
| TJX | 14.797 | $136.33 | 2.1% |
| ABBV | 7.014 | $287.33 | 2.1% |
| VRTX | 3.735 | $524.14 | 2.0% |
| GE | 2.912 | $349.22 | 1.1% |

## Orders queued for next open

none
