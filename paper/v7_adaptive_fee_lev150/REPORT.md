# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 33 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $97,722.75 (-2.28%)** | Cash $404.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.3% | -16.6% | 21.7% | -0.74 | -0.97 | -10.5% | -1.58 |
| SPY | -1.3% | -10.0% | 25.7% | -0.30 | -0.46 | -9.4% | -1.07 |
| QQQ | 0.4% | 3.1% | 37.5% | 0.24 | 0.40 | -11.9% | 0.27 |
| 60/40 | -1.0% | -7.5% | 14.0% | -0.50 | -0.81 | -5.3% | -1.42 |
| EW universe | 0.3% | 2.8% | 28.0% | 0.20 | 0.36 | -10.8% | 0.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 119.534 | $81.13 | 9.9% |
| LULU | 57.536 | $96.18 | 5.7% |
| ASTS | 187.556 | $27.83 | 5.3% |
| ON | 64.864 | $68.99 | 4.6% |
| ZS | 15.394 | $289.42 | 4.6% |
| ADBE | 21.239 | $209.30 | 4.5% |
| NKE | 133.398 | $33.29 | 4.5% |
| BLK | 3.883 | $1,142.03 | 4.5% |
| TMO | 6.057 | $728.27 | 4.5% |
| HON | 18.785 | $234.48 | 4.5% |
| JPM | 14.135 | $311.50 | 4.5% |
| DE | 6.752 | $641.24 | 4.4% |
| BAC | 90.939 | $47.45 | 4.4% |
| SBUX | 40.362 | $106.66 | 4.4% |
| QBTS | 467.395 | $9.18 | 4.4% |
| SO | 44.954 | $94.38 | 4.3% |
| DUK | 32.319 | $129.14 | 4.3% |
| ISRG | 9.489 | $438.28 | 4.3% |
| TJX | 29.709 | $139.58 | 4.2% |
| CL | 42.769 | $96.31 | 4.2% |
| REGN | 2.078 | $1,049.51 | 2.2% |
| MELI | 0.741 | $1,529.80 | 1.2% |

## Orders queued for next open

none
