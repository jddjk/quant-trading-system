# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 36 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $105,013.23 (+5.01%)** | Cash $-10.47

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 5.0% | 42.2% | 23.8% | 1.57 | 1.63 | -6.4% | 6.61 |
| SPY | -2.8% | -18.2% | 24.6% | -0.70 | -1.08 | -9.4% | -1.94 |
| QQQ | -1.3% | -8.7% | 35.9% | -0.10 | -0.16 | -11.9% | -0.73 |
| 60/40 | -1.9% | -13.0% | 13.4% | -0.98 | -1.58 | -5.3% | -2.48 |
| EW universe | -0.7% | -4.9% | 26.9% | -0.08 | -0.13 | -10.8% | -0.45 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| ZS | 18.186 | $304.39 | 5.3% |
| DDOG | 26.987 | $202.44 | 5.2% |
| LULU | 54.911 | $97.86 | 5.1% |
| TMO | 7.185 | $724.79 | 5.0% |
| QBTS | 589.664 | $8.81 | 4.9% |
| NKE | 159.306 | $32.47 | 4.9% |
| REGN | 4.976 | $1,038.25 | 4.9% |
| SNOW | 16.452 | $306.89 | 4.8% |
| ON | 75.694 | $66.52 | 4.8% |
| GE | 14.158 | $351.43 | 4.7% |
| DE | 7.590 | $627.68 | 4.5% |
| ABBV | 16.145 | $291.99 | 4.5% |
| MELI | 3.199 | $1,465.02 | 4.5% |
| UNP | 15.705 | $291.18 | 4.4% |
| DUK | 35.588 | $127.99 | 4.3% |
| SO | 48.324 | $93.27 | 4.3% |
| CL | 47.101 | $94.20 | 4.2% |
| CSCO | 32.286 | $137.38 | 4.2% |
| ISRG | 10.271 | $429.76 | 4.2% |
| FTNT | 19.450 | $214.82 | 4.0% |
| RKLB | 70.778 | $53.46 | 3.6% |
| BLK | 1.820 | $1,121.94 | 1.9% |
| ASTS | 65.716 | $25.19 | 1.6% |
| SHOP | 0.587 | $176.06 | 0.1% |

## Orders queued for next open

SHY 50.0%, NKE 2.5%, ON 2.5%, ZS 2.5%, DDOG 2.5%, LULU 2.5%, QBTS 2.5%, RKLB 2.5%, ASTS 2.5%, TMO 2.5%, REGN 2.5%, SNOW 2.4%, DE 2.3%, ABBV 2.2%, MELI 2.2%, UNP 2.2%, DUK 2.2%, SO 2.1%, CL 2.1%, CSCO 2.1%, ISRG 2.1%, GE 2.1%, BLK 1.0%, SHOP 0.0%
