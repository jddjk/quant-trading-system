# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 35 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $100,689.01 (+0.69%)** | Cash $420.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.7% | 5.2% | 19.7% | 0.34 | 0.36 | -6.4% | 0.82 |
| SPY | -1.9% | -13.0% | 24.9% | -0.44 | -0.67 | -9.4% | -1.39 |
| QQQ | -0.5% | -3.7% | 36.4% | 0.06 | 0.10 | -11.9% | -0.31 |
| 60/40 | -1.4% | -9.9% | 13.6% | -0.69 | -1.11 | -5.3% | -1.88 |
| EW universe | 0.0% | 0.2% | 26.7% | 0.12 | 0.20 | -10.7% | 0.02 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 123.696 | $81.11 | 10.0% |
| LULU | 59.539 | $97.78 | 5.8% |
| ASTS | 194.085 | $26.47 | 5.1% |
| ZS | 15.930 | $293.71 | 4.6% |
| NKE | 138.043 | $33.42 | 4.6% |
| HON | 19.441 | $236.18 | 4.6% |
| BLK | 4.018 | $1,138.94 | 4.5% |
| TMO | 6.268 | $729.65 | 4.5% |
| JPM | 14.628 | $311.19 | 4.5% |
| ON | 67.122 | $67.55 | 4.5% |
| ADBE | 21.978 | $205.01 | 4.5% |
| SBUX | 41.772 | $107.82 | 4.5% |
| DE | 6.988 | $636.11 | 4.4% |
| BAC | 94.193 | $47.19 | 4.4% |
| SO | 46.531 | $94.09 | 4.3% |
| QBTS | 483.667 | $8.99 | 4.3% |
| TJX | 30.751 | $141.18 | 4.3% |
| DUK | 33.452 | $128.91 | 4.3% |
| CL | 44.268 | $95.80 | 4.2% |
| ISRG | 9.795 | $432.49 | 4.2% |
| REGN | 2.150 | $1,048.05 | 2.2% |
| MELI | 0.768 | $1,493.68 | 1.1% |

## Orders queued for next open

none
