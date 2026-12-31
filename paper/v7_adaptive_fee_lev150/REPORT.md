# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 35 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $97,300.34 (-2.70%)** | Cash $404.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.7% | -18.4% | 21.1% | -0.86 | -1.11 | -10.5% | -1.75 |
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
| SHY | 119.534 | $81.11 | 10.0% |
| LULU | 57.536 | $97.78 | 5.8% |
| ASTS | 187.556 | $26.47 | 5.1% |
| ZS | 15.394 | $293.71 | 4.6% |
| NKE | 133.398 | $33.42 | 4.6% |
| HON | 18.785 | $236.18 | 4.6% |
| BLK | 3.883 | $1,138.94 | 4.5% |
| TMO | 6.057 | $729.65 | 4.5% |
| JPM | 14.135 | $311.19 | 4.5% |
| ON | 64.864 | $67.55 | 4.5% |
| ADBE | 21.239 | $205.01 | 4.5% |
| SBUX | 40.362 | $107.82 | 4.5% |
| DE | 6.752 | $636.11 | 4.4% |
| BAC | 90.939 | $47.19 | 4.4% |
| SO | 44.954 | $94.09 | 4.3% |
| QBTS | 467.395 | $8.99 | 4.3% |
| TJX | 29.709 | $141.18 | 4.3% |
| DUK | 32.319 | $128.91 | 4.3% |
| ISRG | 9.489 | $432.49 | 4.2% |
| CL | 42.769 | $95.80 | 4.2% |
| REGN | 2.078 | $1,048.05 | 2.2% |
| MELI | 0.741 | $1,493.68 | 1.1% |

## Orders queued for next open

none
