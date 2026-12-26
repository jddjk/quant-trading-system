# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $100,109.90 (+0.11%)** | Cash $-17.97

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.1% | 0.8% | 33.1% | 0.18 | 0.26 | -8.7% | 0.10 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QBTS | 558.649 | $9.18 | 5.1% |
| INTU | 17.774 | $284.41 | 5.0% |
| ADBE | 24.051 | $209.30 | 5.0% |
| SO | 53.236 | $94.38 | 5.0% |
| NKE | 150.927 | $33.29 | 5.0% |
| DUK | 38.896 | $129.14 | 5.0% |
| PG | 28.417 | $176.49 | 5.0% |
| CL | 52.001 | $96.31 | 5.0% |
| HON | 21.355 | $234.48 | 5.0% |
| LULU | 52.023 | $96.18 | 5.0% |
| ISRG | 11.379 | $438.28 | 5.0% |
| ZS | 17.230 | $289.42 | 5.0% |
| MS | 29.549 | $168.66 | 5.0% |
| ON | 71.712 | $68.99 | 4.9% |
| RKLB | 87.264 | $56.44 | 4.9% |
| AXP | 15.623 | $306.66 | 4.8% |
| ETN | 14.200 | $335.28 | 4.8% |
| TMO | 6.455 | $728.27 | 4.7% |
| MDLZ | 69.573 | $63.89 | 4.4% |
| PFE | 102.161 | $26.71 | 2.7% |
| ASTS | 95.651 | $27.83 | 2.7% |
| CRM | 3.326 | $156.67 | 0.5% |
| KO | 3.880 | $94.07 | 0.4% |

## Orders queued for next open

none
