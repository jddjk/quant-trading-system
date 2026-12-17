# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 27 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $95,697.75 (-4.30%)** | Cash $1,409.30

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.3% | -34.7% | 23.9% | -1.73 | -2.54 | -10.5% | -3.31 |
| SPY | -7.5% | -53.1% | 25.4% | -2.82 | -4.20 | -9.4% | -5.66 |
| QQQ | -5.9% | -44.8% | 38.4% | -1.38 | -2.28 | -11.9% | -3.78 |
| 60/40 | -4.4% | -35.4% | 13.9% | -3.06 | -4.80 | -5.3% | -6.73 |
| EW universe | -5.3% | -40.8% | 28.4% | -1.72 | -3.02 | -10.8% | -3.79 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.5%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 643.436 | $81.50 | 54.8% |
| TMO | 3.088 | $698.45 | 2.3% |
| NKE | 64.199 | $33.59 | 2.3% |
| JPM | 7.329 | $292.01 | 2.2% |
| ZS | 8.127 | $262.15 | 2.2% |
| REGN | 2.078 | $1,022.52 | 2.2% |
| BLK | 1.935 | $1,082.60 | 2.2% |
| GD | 5.792 | $358.98 | 2.2% |
| TJX | 14.797 | $139.82 | 2.2% |
| BAC | 45.320 | $44.78 | 2.1% |
| SO | 22.353 | $90.74 | 2.1% |
| DE | 3.347 | $604.01 | 2.1% |
| ON | 31.218 | $64.65 | 2.1% |
| HON | 9.330 | $215.94 | 2.1% |
| SBUX | 19.999 | $100.61 | 2.1% |
| CL | 21.340 | $94.25 | 2.1% |
| ABBV | 7.014 | $284.50 | 2.1% |
| DUK | 16.097 | $123.92 | 2.1% |
| UNP | 7.198 | $275.75 | 2.1% |
| VRTX | 3.735 | $516.94 | 2.0% |
| ISRG | 4.724 | $407.17 | 2.0% |
| GE | 2.912 | $320.20 | 1.0% |

## Orders queued for next open

none
