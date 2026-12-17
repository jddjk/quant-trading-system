# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 27 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $102,645.32 (+2.65%)** | Cash $415.56

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.6% | 28.8% | 27.3% | 0.99 | 1.08 | -6.4% | 4.51 |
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
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 630.510 | $81.50 | 50.1% |
| ON | 45.134 | $64.65 | 2.8% |
| DDOG | 13.889 | $186.30 | 2.5% |
| REGN | 2.515 | $1,022.52 | 2.5% |
| TMO | 3.629 | $698.45 | 2.5% |
| FTNT | 14.511 | $174.13 | 2.5% |
| PANW | 5.504 | $455.27 | 2.4% |
| LULU | 26.350 | $90.50 | 2.3% |
| SNOW | 8.327 | $280.84 | 2.3% |
| ABBV | 8.166 | $284.50 | 2.3% |
| DE | 3.831 | $604.01 | 2.3% |
| ZS | 8.753 | $262.15 | 2.2% |
| GE | 7.146 | $320.20 | 2.2% |
| MELI | 1.613 | $1,418.38 | 2.2% |
| CL | 23.725 | $94.25 | 2.2% |
| DUK | 17.996 | $123.92 | 2.2% |
| SO | 24.382 | $90.74 | 2.2% |
| UNP | 7.942 | $275.75 | 2.1% |
| SHOP | 12.661 | $168.26 | 2.1% |
| ISRG | 5.196 | $407.17 | 2.1% |
| NKE | 61.766 | $33.59 | 2.0% |
| CSCO | 16.376 | $120.15 | 1.9% |
| BLK | 0.925 | $1,082.60 | 1.0% |
| CRWD | 3.445 | $235.13 | 0.8% |

## Orders queued for next open

none
