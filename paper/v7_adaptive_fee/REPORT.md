# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 31 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $100,118.97 (+0.12%)** | Cash $1,461.42

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.1% | 1.0% | 20.9% | 0.15 | 0.16 | -6.4% | 0.16 |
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
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 665.840 | $81.07 | 53.9% |
| ZS | 8.410 | $282.74 | 2.4% |
| JPM | 7.582 | $307.50 | 2.3% |
| TMO | 3.195 | $718.05 | 2.3% |
| GD | 5.994 | $378.31 | 2.3% |
| BLK | 2.002 | $1,118.57 | 2.2% |
| REGN | 2.150 | $1,032.19 | 2.2% |
| HON | 9.656 | $229.11 | 2.2% |
| ON | 32.306 | $68.06 | 2.2% |
| DE | 3.463 | $630.77 | 2.2% |
| BAC | 46.939 | $46.53 | 2.2% |
| SBUX | 20.696 | $104.72 | 2.2% |
| NKE | 66.435 | $32.62 | 2.2% |
| SO | 23.136 | $92.81 | 2.1% |
| UNP | 7.450 | $284.78 | 2.1% |
| DUK | 16.660 | $126.88 | 2.1% |
| TJX | 15.315 | $137.51 | 2.1% |
| ISRG | 4.876 | $431.72 | 2.1% |
| CL | 22.087 | $95.11 | 2.1% |
| ABBV | 7.260 | $288.17 | 2.1% |
| VRTX | 3.868 | $517.44 | 2.0% |
| GE | 3.006 | $347.91 | 1.0% |

## Orders queued for next open

SHY 10.0%, ASTS 5.8%, LULU 5.5%, JPM 4.5%, ZS 4.5%, NKE 4.5%, ON 4.5%, TMO 4.5%, ADBE 4.5%, QBTS 4.5%, BLK 4.5%, HON 4.5%, DE 4.4%, BAC 4.4%, SBUX 4.4%, SO 4.3%, DUK 4.3%, TJX 4.2%, ISRG 4.2%, CL 4.2%, REGN 2.3%, MELI 1.2%, CRM 0.4%
