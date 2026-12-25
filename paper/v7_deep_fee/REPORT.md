# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 32 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $104,942.45 (+4.94%)** | Cash $-246.78

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.9% | 48.0% | 25.1% | 1.68 | 1.74 | -6.4% | 7.52 |
| SPY | -2.1% | -15.9% | 26.0% | -0.53 | -0.81 | -9.4% | -1.69 |
| QQQ | -0.1% | -1.1% | 38.1% | 0.15 | 0.25 | -11.9% | -0.09 |
| 60/40 | -1.4% | -11.1% | 14.1% | -0.73 | -1.19 | -5.3% | -2.11 |
| EW universe | -0.2% | -1.9% | 28.4% | 0.06 | 0.12 | -10.8% | -0.18 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 643.952 | $81.08 | 49.8% |
| LULU | 32.450 | $95.47 | 3.0% |
| FTNT | 14.511 | $199.41 | 2.8% |
| NKE | 82.515 | $33.01 | 2.6% |
| DDOG | 13.889 | $195.20 | 2.6% |
| REGN | 2.515 | $1,043.34 | 2.5% |
| TMO | 3.629 | $719.78 | 2.5% |
| GE | 7.146 | $356.07 | 2.4% |
| ON | 36.615 | $69.32 | 2.4% |
| ZS | 8.753 | $287.24 | 2.4% |
| MELI | 1.613 | $1,517.36 | 2.3% |
| DE | 3.831 | $638.08 | 2.3% |
| SNOW | 8.327 | $292.95 | 2.3% |
| ABBV | 8.166 | $290.74 | 2.3% |
| DUK | 17.996 | $127.59 | 2.2% |
| UNP | 7.942 | $288.90 | 2.2% |
| SO | 24.382 | $93.43 | 2.2% |
| CL | 23.725 | $95.81 | 2.2% |
| ISRG | 5.196 | $436.00 | 2.2% |
| SHOP | 12.661 | $178.48 | 2.2% |
| QBTS | 240.326 | $8.97 | 2.1% |
| CSCO | 16.376 | $131.09 | 2.0% |
| BLK | 0.925 | $1,129.72 | 1.0% |

## Orders queued for next open

NKE 5.0%, ON 5.0%, LULU 5.0%, QBTS 5.0%, DDOG 5.0%, ZS 5.0%, REGN 5.0%, TMO 4.9%, GE 4.8%, MELI 4.6%, DE 4.6%, SNOW 4.6%, ABBV 4.5%, DUK 4.3%, UNP 4.3%, SO 4.3%, CL 4.3%, ISRG 4.3%, CSCO 4.1%, RKLB 3.8%, FTNT 3.7%, BLK 2.0%, ASTS 1.8%, SHOP 0.1%
