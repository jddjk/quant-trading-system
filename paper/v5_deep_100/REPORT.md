# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $98,956.60 (-1.04%)** | Cash $-1,121.99

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.0% | -8.2% | 34.1% | -0.08 | -0.11 | -8.7% | -0.94 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 606.234 | $81.07 | 49.7% |
| KO | 30.250 | $93.28 | 2.9% |
| LULU | 30.744 | $91.71 | 2.8% |
| CL | 29.564 | $95.11 | 2.8% |
| SO | 30.114 | $92.81 | 2.8% |
| DUK | 21.754 | $126.88 | 2.8% |
| ZS | 9.734 | $282.74 | 2.8% |
| ON | 38.806 | $68.06 | 2.7% |
| TMO | 3.580 | $718.05 | 2.6% |
| ISRG | 5.916 | $431.72 | 2.6% |
| NKE | 78.176 | $32.62 | 2.6% |
| NEE | 30.635 | $83.04 | 2.6% |
| MS | 15.166 | $167.29 | 2.6% |
| PG | 14.123 | $173.94 | 2.5% |
| AXP | 8.113 | $300.29 | 2.5% |
| ADBE | 11.795 | $205.89 | 2.5% |
| ETN | 7.316 | $329.44 | 2.4% |
| MDLZ | 35.924 | $62.66 | 2.3% |
| HON | 9.687 | $229.11 | 2.2% |
| T | 75.229 | $23.95 | 1.8% |
| PFE | 52.825 | $26.27 | 1.4% |
| QBTS | 135.272 | $9.38 | 1.3% |
| COP | 0.841 | $135.24 | 0.1% |

## Orders queued for next open

none
