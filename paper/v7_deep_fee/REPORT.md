# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 29 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $104,323.11 (+4.32%)** | Cash $415.56

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.3% | 46.4% | 26.4% | 1.66 | 1.76 | -6.4% | 7.26 |
| SPY | -3.4% | -26.5% | 27.0% | -0.88 | -1.40 | -9.4% | -2.83 |
| QQQ | -0.2% | -1.9% | 39.8% | 0.20 | 0.34 | -11.9% | -0.16 |
| 60/40 | -2.3% | -18.6% | 14.6% | -1.09 | -1.83 | -5.3% | -3.53 |
| EW universe | -0.4% | -3.7% | 29.8% | 0.10 | 0.18 | -10.8% | -0.35 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 630.510 | $81.11 | 49.0% |
| ON | 45.134 | $71.80 | 3.1% |
| DDOG | 13.889 | $203.12 | 2.7% |
| FTNT | 14.511 | $189.82 | 2.6% |
| PANW | 5.504 | $487.45 | 2.6% |
| REGN | 2.515 | $1,029.90 | 2.5% |
| TMO | 3.629 | $712.39 | 2.5% |
| ZS | 8.753 | $284.45 | 2.4% |
| SNOW | 8.327 | $294.88 | 2.4% |
| GE | 7.146 | $339.44 | 2.3% |
| LULU | 26.350 | $90.66 | 2.3% |
| DE | 3.831 | $622.73 | 2.3% |
| MELI | 1.613 | $1,456.64 | 2.3% |
| ABBV | 8.166 | $285.17 | 2.2% |
| CL | 23.725 | $95.20 | 2.2% |
| DUK | 17.996 | $125.48 | 2.2% |
| UNP | 7.942 | $281.92 | 2.1% |
| SO | 24.382 | $91.78 | 2.1% |
| ISRG | 5.196 | $417.49 | 2.1% |
| CSCO | 16.376 | $130.97 | 2.1% |
| SHOP | 12.661 | $165.71 | 2.0% |
| NKE | 61.766 | $31.75 | 1.9% |
| BLK | 0.925 | $1,106.31 | 1.0% |
| CRWD | 3.445 | $255.14 | 0.8% |

## Orders queued for next open

SHY 50.0%, LULU 2.8%, ON 2.5%, NKE 2.5%, DDOG 2.5%, ZS 2.5%, QBTS 2.5%, FTNT 2.5%, REGN 2.5%, TMO 2.4%, SNOW 2.3%, GE 2.3%, DE 2.3%, MELI 2.2%, ABBV 2.2%, CL 2.1%, DUK 2.1%, UNP 2.1%, SO 2.1%, ISRG 2.1%, CSCO 2.0%, SHOP 2.0%, BLK 1.0%, RKLB 0.4%
