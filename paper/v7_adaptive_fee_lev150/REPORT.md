# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 34 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $97,430.46 (-2.57%)** | Cash $404.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.6% | -18.0% | 21.4% | -0.83 | -1.08 | -10.5% | -1.72 |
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
| SHY | 119.534 | $81.12 | 10.0% |
| LULU | 57.536 | $99.08 | 5.9% |
| ASTS | 187.556 | $26.50 | 5.1% |
| NKE | 133.398 | $33.69 | 4.6% |
| ON | 64.864 | $69.19 | 4.6% |
| ZS | 15.394 | $289.85 | 4.6% |
| BLK | 3.883 | $1,141.53 | 4.5% |
| HON | 18.785 | $234.90 | 4.5% |
| TMO | 6.057 | $727.25 | 4.5% |
| JPM | 14.135 | $311.42 | 4.5% |
| ADBE | 21.239 | $207.25 | 4.5% |
| SBUX | 40.362 | $107.89 | 4.5% |
| DE | 6.752 | $639.28 | 4.4% |
| BAC | 90.939 | $47.23 | 4.4% |
| SO | 44.954 | $94.43 | 4.4% |
| TJX | 29.709 | $140.74 | 4.3% |
| DUK | 32.319 | $129.10 | 4.3% |
| ISRG | 9.489 | $436.40 | 4.3% |
| CL | 42.769 | $95.72 | 4.2% |
| QBTS | 467.395 | $8.72 | 4.2% |
| REGN | 2.078 | $1,040.00 | 2.2% |
| MELI | 0.741 | $1,515.59 | 1.2% |

## Orders queued for next open

none
