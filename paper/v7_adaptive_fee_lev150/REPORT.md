# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 28 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $96,340.56 (-3.66%)** | Cash $1,409.30

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.7% | -29.4% | 23.6% | -1.36 | -1.97 | -10.5% | -2.81 |
| SPY | -4.5% | -34.7% | 27.2% | -1.39 | -2.22 | -9.4% | -3.70 |
| QQQ | -1.8% | -15.3% | 40.2% | -0.22 | -0.38 | -11.9% | -1.29 |
| 60/40 | -2.8% | -23.5% | 14.7% | -1.67 | -2.79 | -5.3% | -4.46 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.53 | -0.98 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 643.436 | $81.36 | 54.3% |
| ON | 31.218 | $70.80 | 2.3% |
| JPM | 7.329 | $300.90 | 2.3% |
| TMO | 3.088 | $712.05 | 2.3% |
| ZS | 8.127 | $268.91 | 2.3% |
| NKE | 64.199 | $34.01 | 2.3% |
| REGN | 2.078 | $1,023.72 | 2.2% |
| BLK | 1.935 | $1,093.04 | 2.2% |
| BAC | 45.320 | $46.11 | 2.2% |
| GD | 5.792 | $359.28 | 2.2% |
| HON | 9.330 | $221.11 | 2.1% |
| SBUX | 19.999 | $102.78 | 2.1% |
| TJX | 14.797 | $138.80 | 2.1% |
| DE | 3.347 | $613.52 | 2.1% |
| SO | 22.353 | $91.70 | 2.1% |
| DUK | 16.097 | $125.28 | 2.1% |
| CL | 21.340 | $94.25 | 2.1% |
| UNP | 7.198 | $278.78 | 2.1% |
| ABBV | 7.014 | $284.88 | 2.1% |
| VRTX | 3.735 | $528.35 | 2.0% |
| ISRG | 4.724 | $410.22 | 2.0% |
| GE | 2.912 | $331.85 | 1.0% |

## Orders queued for next open

none
