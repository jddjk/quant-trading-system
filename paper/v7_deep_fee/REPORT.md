# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 34 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $105,312.08 (+5.31%)** | Cash $-10.47

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 5.3% | 48.5% | 24.4% | 1.72 | 1.78 | -6.4% | 7.59 |
| SPY | -1.6% | -11.3% | 25.3% | -0.36 | -0.54 | -9.4% | -1.20 |
| QQQ | 0.1% | 0.6% | 36.9% | 0.18 | 0.29 | -11.9% | 0.05 |
| 60/40 | -1.1% | -8.2% | 13.8% | -0.56 | -0.89 | -5.3% | -1.56 |
| EW universe | 0.2% | 1.4% | 27.6% | 0.16 | 0.28 | -10.8% | 0.13 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 54.911 | $99.08 | 5.2% |
| NKE | 159.306 | $33.69 | 5.1% |
| ZS | 18.186 | $289.85 | 5.0% |
| DDOG | 26.987 | $194.53 | 5.0% |
| ON | 75.694 | $69.19 | 5.0% |
| TMO | 7.185 | $727.25 | 5.0% |
| REGN | 4.976 | $1,040.00 | 4.9% |
| QBTS | 589.664 | $8.72 | 4.9% |
| GE | 14.158 | $359.23 | 4.8% |
| SNOW | 16.452 | $302.31 | 4.7% |
| DE | 7.590 | $639.28 | 4.6% |
| MELI | 3.199 | $1,515.59 | 4.6% |
| ABBV | 16.145 | $293.21 | 4.5% |
| UNP | 15.705 | $292.92 | 4.4% |
| DUK | 35.588 | $129.10 | 4.4% |
| SO | 48.324 | $94.43 | 4.3% |
| CL | 47.101 | $95.72 | 4.3% |
| ISRG | 10.271 | $436.40 | 4.3% |
| CSCO | 32.286 | $132.20 | 4.1% |
| FTNT | 19.450 | $202.79 | 3.7% |
| RKLB | 70.778 | $54.21 | 3.6% |
| BLK | 1.820 | $1,141.53 | 2.0% |
| ASTS | 65.716 | $26.50 | 1.7% |
| SHOP | 0.587 | $175.07 | 0.1% |

## Orders queued for next open

none
