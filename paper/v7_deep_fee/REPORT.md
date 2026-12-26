# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 33 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $105,719.20 (+5.72%)** | Cash $-17.12

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 5.7% | 55.0% | 24.8% | 1.86 | 1.90 | -6.4% | 8.61 |
| SPY | -1.3% | -10.0% | 25.7% | -0.30 | -0.46 | -9.4% | -1.07 |
| QQQ | 0.4% | 3.1% | 37.5% | 0.24 | 0.40 | -11.9% | 0.27 |
| 60/40 | -1.0% | -7.5% | 14.0% | -0.50 | -0.81 | -5.3% | -1.42 |
| EW universe | 0.3% | 2.8% | 28.0% | 0.20 | 0.36 | -10.8% | 0.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QBTS | 589.664 | $9.18 | 5.1% |
| DDOG | 26.987 | $196.83 | 5.0% |
| NKE | 159.306 | $33.29 | 5.0% |
| LULU | 54.911 | $96.18 | 5.0% |
| ZS | 18.186 | $289.42 | 5.0% |
| TMO | 7.185 | $728.27 | 4.9% |
| REGN | 4.976 | $1,049.51 | 4.9% |
| ON | 75.694 | $68.99 | 4.9% |
| GE | 14.158 | $360.12 | 4.8% |
| SNOW | 16.452 | $298.45 | 4.6% |
| MELI | 3.199 | $1,529.80 | 4.6% |
| DE | 7.590 | $641.24 | 4.6% |
| ABBV | 16.145 | $292.62 | 4.5% |
| DUK | 35.588 | $129.14 | 4.3% |
| SO | 48.324 | $94.38 | 4.3% |
| UNP | 15.705 | $290.10 | 4.3% |
| CL | 47.101 | $96.31 | 4.3% |
| ISRG | 10.271 | $438.28 | 4.3% |
| CSCO | 32.286 | $133.23 | 4.1% |
| RKLB | 70.778 | $56.44 | 3.8% |
| FTNT | 19.450 | $202.14 | 3.7% |
| BLK | 1.820 | $1,142.03 | 2.0% |
| ASTS | 65.716 | $27.83 | 1.7% |
| SHOP | 0.587 | $179.99 | 0.1% |

## Orders queued for next open

none
