# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 30 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $104,772.78 (+4.77%)** | Cash $-246.66

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.8% | 50.0% | 26.0% | 1.69 | 1.76 | -6.4% | 7.83 |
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
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 643.952 | $81.05 | 49.8% |
| LULU | 32.450 | $89.94 | 2.8% |
| DDOG | 13.889 | $204.14 | 2.7% |
| FTNT | 14.511 | $195.13 | 2.7% |
| NKE | 82.515 | $32.39 | 2.6% |
| TMO | 3.629 | $721.57 | 2.5% |
| ON | 36.615 | $71.07 | 2.5% |
| REGN | 2.515 | $1,029.86 | 2.5% |
| QBTS | 240.326 | $10.49 | 2.4% |
| ZS | 8.753 | $286.19 | 2.4% |
| GE | 7.146 | $349.22 | 2.4% |
| SNOW | 8.327 | $296.92 | 2.4% |
| DE | 3.831 | $627.04 | 2.3% |
| MELI | 1.613 | $1,488.75 | 2.3% |
| ABBV | 8.166 | $287.33 | 2.2% |
| DUK | 17.996 | $125.64 | 2.2% |
| SO | 24.382 | $92.14 | 2.1% |
| UNP | 7.942 | $282.65 | 2.1% |
| CL | 23.725 | $94.53 | 2.1% |
| ISRG | 5.196 | $429.90 | 2.1% |
| SHOP | 12.661 | $173.65 | 2.1% |
| CSCO | 16.376 | $131.50 | 2.1% |
| BLK | 0.925 | $1,117.80 | 1.0% |

## Orders queued for next open

none
