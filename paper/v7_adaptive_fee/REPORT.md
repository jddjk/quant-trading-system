# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 34 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $100,823.58 (+0.82%)** | Cash $420.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.8% | 6.5% | 20.0% | 0.39 | 0.41 | -6.4% | 1.02 |
| SPY | -1.6% | -11.3% | 25.3% | -0.36 | -0.54 | -9.4% | -1.20 |
| QQQ | 0.1% | 0.6% | 36.9% | 0.18 | 0.29 | -11.9% | 0.05 |
| 60/40 | -1.1% | -8.2% | 13.8% | -0.56 | -0.89 | -5.3% | -1.56 |
| EW universe | 0.2% | 1.2% | 27.8% | 0.16 | 0.26 | -10.9% | 0.11 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 123.696 | $81.12 | 10.0% |
| LULU | 59.539 | $99.08 | 5.9% |
| ASTS | 194.085 | $26.50 | 5.1% |
| NKE | 138.043 | $33.69 | 4.6% |
| ON | 67.122 | $69.19 | 4.6% |
| ZS | 15.930 | $289.85 | 4.6% |
| BLK | 4.018 | $1,141.53 | 4.5% |
| HON | 19.441 | $234.90 | 4.5% |
| TMO | 6.268 | $727.25 | 4.5% |
| JPM | 14.628 | $311.42 | 4.5% |
| ADBE | 21.978 | $207.25 | 4.5% |
| SBUX | 41.772 | $107.89 | 4.5% |
| DE | 6.988 | $639.28 | 4.4% |
| BAC | 94.193 | $47.23 | 4.4% |
| SO | 46.531 | $94.43 | 4.4% |
| TJX | 30.751 | $140.74 | 4.3% |
| DUK | 33.452 | $129.10 | 4.3% |
| ISRG | 9.795 | $436.40 | 4.2% |
| CL | 44.268 | $95.72 | 4.2% |
| QBTS | 483.667 | $8.72 | 4.2% |
| REGN | 2.150 | $1,040.00 | 2.2% |
| MELI | 0.768 | $1,515.59 | 1.2% |

## Orders queued for next open

none
