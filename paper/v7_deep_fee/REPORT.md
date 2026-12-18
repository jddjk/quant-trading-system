# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 28 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $103,747.09 (+3.75%)** | Cash $415.56

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.7% | 41.0% | 26.9% | 1.40 | 1.50 | -6.4% | 6.42 |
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
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 630.510 | $81.36 | 49.4% |
| ON | 45.134 | $70.80 | 3.1% |
| DDOG | 13.889 | $201.23 | 2.7% |
| FTNT | 14.511 | $179.48 | 2.5% |
| TMO | 3.629 | $712.05 | 2.5% |
| REGN | 2.515 | $1,023.72 | 2.5% |
| PANW | 5.504 | $465.99 | 2.5% |
| LULU | 26.350 | $92.37 | 2.3% |
| SNOW | 8.327 | $285.05 | 2.3% |
| GE | 7.146 | $331.85 | 2.3% |
| ZS | 8.753 | $268.91 | 2.3% |
| DE | 3.831 | $613.52 | 2.3% |
| MELI | 1.613 | $1,445.32 | 2.2% |
| ABBV | 8.166 | $284.88 | 2.2% |
| DUK | 17.996 | $125.28 | 2.2% |
| CL | 23.725 | $94.25 | 2.2% |
| SO | 24.382 | $91.70 | 2.2% |
| UNP | 7.942 | $278.78 | 2.1% |
| ISRG | 5.196 | $410.22 | 2.1% |
| SHOP | 12.661 | $166.63 | 2.0% |
| NKE | 61.766 | $34.01 | 2.0% |
| CSCO | 16.376 | $125.22 | 2.0% |
| BLK | 0.925 | $1,093.04 | 1.0% |
| CRWD | 3.445 | $241.10 | 0.8% |

## Orders queued for next open

none
