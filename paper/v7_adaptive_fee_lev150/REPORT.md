# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 31 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $96,749.58 (-3.25%)** | Cash $1,409.30

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.3% | -24.2% | 22.3% | -1.12 | -1.50 | -10.5% | -2.31 |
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
| SHY | 643.436 | $81.07 | 53.9% |
| ZS | 8.127 | $282.74 | 2.4% |
| JPM | 7.329 | $307.50 | 2.3% |
| TMO | 3.088 | $718.05 | 2.3% |
| GD | 5.792 | $378.31 | 2.3% |
| BLK | 1.935 | $1,118.57 | 2.2% |
| REGN | 2.078 | $1,032.19 | 2.2% |
| HON | 9.330 | $229.11 | 2.2% |
| ON | 31.218 | $68.06 | 2.2% |
| DE | 3.347 | $630.77 | 2.2% |
| BAC | 45.320 | $46.53 | 2.2% |
| SBUX | 19.999 | $104.72 | 2.2% |
| NKE | 64.199 | $32.62 | 2.2% |
| SO | 22.353 | $92.81 | 2.1% |
| UNP | 7.198 | $284.78 | 2.1% |
| DUK | 16.097 | $126.88 | 2.1% |
| ISRG | 4.724 | $431.72 | 2.1% |
| TJX | 14.797 | $137.51 | 2.1% |
| CL | 21.340 | $95.11 | 2.1% |
| ABBV | 7.014 | $288.17 | 2.1% |
| VRTX | 3.735 | $517.44 | 2.0% |
| GE | 2.912 | $347.91 | 1.0% |

## Orders queued for next open

SHY 10.0%, ASTS 5.8%, LULU 5.5%, JPM 4.5%, ZS 4.5%, ON 4.5%, NKE 4.5%, TMO 4.5%, ADBE 4.5%, QBTS 4.5%, BLK 4.5%, HON 4.5%, DE 4.4%, BAC 4.4%, SBUX 4.4%, SO 4.3%, DUK 4.3%, ISRG 4.3%, TJX 4.2%, CL 4.2%, REGN 2.3%, MELI 1.2%, CRM 0.4%
