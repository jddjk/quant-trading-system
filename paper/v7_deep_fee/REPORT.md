# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 37 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $104,249.48 (+4.25%)** | Cash $-67.51

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.2% | 33.8% | 23.5% | 1.41 | 1.49 | -6.4% | 5.30 |
| SPY | -3.6% | -22.5% | 24.4% | -0.85 | -1.32 | -9.4% | -2.40 |
| QQQ | -2.3% | -15.1% | 35.5% | -0.25 | -0.41 | -11.9% | -1.27 |
| 60/40 | -2.8% | -18.1% | 13.4% | -1.27 | -2.10 | -5.3% | -3.45 |
| EW universe | -1.6% | -10.5% | 26.6% | -0.24 | -0.39 | -10.8% | -0.98 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 645.577 | $80.92 | 50.1% |
| LULU | 27.002 | $98.66 | 2.6% |
| NKE | 81.349 | $32.44 | 2.5% |
| ON | 39.694 | $65.46 | 2.5% |
| ASTS | 104.587 | $24.83 | 2.5% |
| TMO | 3.589 | $720.36 | 2.5% |
| ZS | 8.569 | $301.12 | 2.5% |
| DDOG | 12.795 | $200.73 | 2.5% |
| RKLB | 49.309 | $51.95 | 2.5% |
| QBTS | 301.939 | $8.45 | 2.4% |
| REGN | 2.484 | $1,026.73 | 2.4% |
| SNOW | 8.151 | $312.80 | 2.4% |
| MELI | 1.598 | $1,478.85 | 2.3% |
| ABBV | 8.049 | $290.78 | 2.2% |
| DE | 3.800 | $615.51 | 2.2% |
| UNP | 7.864 | $288.77 | 2.2% |
| DUK | 17.807 | $127.08 | 2.2% |
| SO | 24.150 | $92.63 | 2.1% |
| CL | 23.526 | $94.06 | 2.1% |
| ISRG | 5.118 | $430.44 | 2.1% |
| CSCO | 16.113 | $134.31 | 2.1% |
| GE | 6.246 | $340.96 | 2.0% |
| BLK | 0.912 | $1,104.59 | 1.0% |
| SHOP | 0.587 | $172.11 | 0.1% |

## Orders queued for next open

SHY 50.0%, NKE 2.5%, LULU 2.5%, ON 2.5%, QBTS 2.5%, ASTS 2.5%, RKLB 2.5%, TMO 2.5%, ZS 2.5%, DDOG 2.5%, REGN 2.4%, SNOW 2.4%, MELI 2.3%, ABBV 2.2%, DE 2.2%, UNP 2.2%, DUK 2.2%, SO 2.1%, CL 2.1%, ISRG 2.1%, CSCO 2.1%, GE 2.0%, BLK 1.0%, SHOP 0.1%
