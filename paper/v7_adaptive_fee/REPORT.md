# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 33 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $101,126.01 (+1.13%)** | Cash $420.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.1% | 9.2% | 20.3% | 0.50 | 0.53 | -6.4% | 1.45 |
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
| SHY | 123.696 | $81.13 | 9.9% |
| LULU | 59.539 | $96.18 | 5.7% |
| ASTS | 194.085 | $27.83 | 5.3% |
| ON | 67.122 | $68.99 | 4.6% |
| ZS | 15.930 | $289.42 | 4.6% |
| ADBE | 21.978 | $209.30 | 4.5% |
| NKE | 138.043 | $33.29 | 4.5% |
| BLK | 4.018 | $1,142.03 | 4.5% |
| TMO | 6.268 | $728.27 | 4.5% |
| HON | 19.441 | $234.48 | 4.5% |
| JPM | 14.628 | $311.50 | 4.5% |
| DE | 6.988 | $641.24 | 4.4% |
| BAC | 94.193 | $47.45 | 4.4% |
| SBUX | 41.772 | $106.66 | 4.4% |
| QBTS | 483.667 | $9.18 | 4.4% |
| SO | 46.531 | $94.38 | 4.3% |
| DUK | 33.452 | $129.14 | 4.3% |
| ISRG | 9.795 | $438.28 | 4.2% |
| TJX | 30.751 | $139.58 | 4.2% |
| CL | 44.268 | $96.31 | 4.2% |
| REGN | 2.150 | $1,049.51 | 2.2% |
| MELI | 0.768 | $1,529.80 | 1.2% |

## Orders queued for next open

none
