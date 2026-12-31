# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 35 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $105,359.67 (+5.36%)** | Cash $-10.47

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 5.4% | 47.3% | 24.1% | 1.71 | 1.75 | -6.4% | 7.40 |
| SPY | -1.9% | -13.0% | 24.9% | -0.44 | -0.67 | -9.4% | -1.39 |
| QQQ | -0.5% | -3.7% | 36.4% | 0.06 | 0.10 | -11.9% | -0.31 |
| 60/40 | -1.4% | -9.9% | 13.6% | -0.69 | -1.11 | -5.3% | -1.88 |
| EW universe | 0.0% | 0.2% | 26.7% | 0.12 | 0.20 | -10.7% | 0.02 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 54.911 | $97.78 | 5.1% |
| ZS | 18.186 | $293.71 | 5.1% |
| NKE | 159.306 | $33.42 | 5.1% |
| QBTS | 589.664 | $8.99 | 5.0% |
| DDOG | 26.987 | $195.04 | 5.0% |
| TMO | 7.185 | $729.65 | 5.0% |
| REGN | 4.976 | $1,048.05 | 4.9% |
| ON | 75.694 | $67.55 | 4.9% |
| GE | 14.158 | $354.47 | 4.8% |
| SNOW | 16.452 | $303.62 | 4.7% |
| DE | 7.590 | $636.11 | 4.6% |
| MELI | 3.199 | $1,493.68 | 4.5% |
| ABBV | 16.145 | $295.04 | 4.5% |
| UNP | 15.705 | $293.47 | 4.4% |
| DUK | 35.588 | $128.91 | 4.4% |
| SO | 48.324 | $94.09 | 4.3% |
| CL | 47.101 | $95.80 | 4.3% |
| ISRG | 10.271 | $432.49 | 4.2% |
| CSCO | 32.286 | $134.95 | 4.1% |
| FTNT | 19.450 | $208.01 | 3.8% |
| RKLB | 70.778 | $53.67 | 3.6% |
| BLK | 1.820 | $1,138.94 | 2.0% |
| ASTS | 65.716 | $26.47 | 1.7% |
| SHOP | 0.587 | $177.28 | 0.1% |

## Orders queued for next open

none
