# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 31 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $104,484.20 (+4.48%)** | Cash $-246.72

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.5% | 44.6% | 25.6% | 1.57 | 1.65 | -6.4% | 6.98 |
| SPY | -2.9% | -21.7% | 26.3% | -0.77 | -1.21 | -9.4% | -2.32 |
| QQQ | -1.3% | -10.6% | 38.6% | -0.10 | -0.17 | -11.9% | -0.89 |
| 60/40 | -1.9% | -14.9% | 14.3% | -1.00 | -1.65 | -5.3% | -2.83 |
| EW universe | -0.8% | -6.6% | 28.9% | -0.10 | -0.17 | -10.8% | -0.62 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 643.952 | $81.07 | 50.0% |
| LULU | 32.450 | $91.71 | 2.8% |
| FTNT | 14.511 | $196.73 | 2.7% |
| DDOG | 13.889 | $196.45 | 2.6% |
| NKE | 82.515 | $32.62 | 2.6% |
| TMO | 3.629 | $718.05 | 2.5% |
| REGN | 2.515 | $1,032.19 | 2.5% |
| ON | 36.615 | $68.06 | 2.4% |
| GE | 7.146 | $347.91 | 2.4% |
| ZS | 8.753 | $282.74 | 2.4% |
| SNOW | 8.327 | $294.59 | 2.3% |
| MELI | 1.613 | $1,508.90 | 2.3% |
| DE | 3.831 | $630.77 | 2.3% |
| ABBV | 8.166 | $288.17 | 2.3% |
| DUK | 17.996 | $126.88 | 2.2% |
| SO | 24.382 | $92.81 | 2.2% |
| UNP | 7.942 | $284.78 | 2.2% |
| CL | 23.725 | $95.11 | 2.2% |
| QBTS | 240.326 | $9.38 | 2.2% |
| ISRG | 5.196 | $431.72 | 2.1% |
| SHOP | 12.661 | $176.01 | 2.1% |
| CSCO | 16.376 | $130.62 | 2.0% |
| BLK | 0.925 | $1,118.57 | 1.0% |

## Orders queued for next open

none
