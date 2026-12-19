# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 29 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $96,567.68 (-3.43%)** | Cash $1,409.30

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.4% | -27.0% | 23.1% | -1.12 | -1.60 | -10.5% | -2.58 |
| SPY | -3.4% | -26.5% | 27.0% | -0.88 | -1.40 | -9.4% | -2.83 |
| QQQ | -0.2% | -1.9% | 39.8% | 0.20 | 0.34 | -11.9% | -0.16 |
| 60/40 | -2.3% | -18.6% | 14.6% | -1.09 | -1.83 | -5.3% | -3.53 |
| EW universe | -0.4% | -3.7% | 29.8% | 0.10 | 0.18 | -10.8% | -0.35 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 643.436 | $81.11 | 54.0% |
| ZS | 8.127 | $284.45 | 2.4% |
| ON | 31.218 | $71.80 | 2.3% |
| JPM | 7.329 | $304.23 | 2.3% |
| TMO | 3.088 | $712.39 | 2.3% |
| BLK | 1.935 | $1,106.31 | 2.2% |
| REGN | 2.078 | $1,029.90 | 2.2% |
| GD | 5.792 | $367.42 | 2.2% |
| HON | 9.330 | $227.50 | 2.2% |
| BAC | 45.320 | $46.56 | 2.2% |
| SBUX | 19.999 | $104.88 | 2.2% |
| DE | 3.347 | $622.73 | 2.2% |
| TJX | 14.797 | $140.01 | 2.1% |
| SO | 22.353 | $91.78 | 2.1% |
| NKE | 64.199 | $31.75 | 2.1% |
| CL | 21.340 | $95.20 | 2.1% |
| UNP | 7.198 | $281.92 | 2.1% |
| DUK | 16.097 | $125.48 | 2.1% |
| ABBV | 7.014 | $285.17 | 2.1% |
| ISRG | 4.724 | $417.49 | 2.0% |
| VRTX | 3.735 | $524.96 | 2.0% |
| GE | 2.912 | $339.44 | 1.0% |

## Orders queued for next open

none
