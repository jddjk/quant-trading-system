# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $99,578.81 (-0.42%)** | Cash $-17.97

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -3.1% | 32.7% | 0.06 | 0.08 | -8.7% | -0.35 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.6% | 0.99 | 1.73 | -10.8% | 2.66 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 52.023 | $99.08 | 5.2% |
| NKE | 150.927 | $33.69 | 5.1% |
| SO | 53.236 | $94.43 | 5.0% |
| DUK | 38.896 | $129.10 | 5.0% |
| HON | 21.355 | $234.90 | 5.0% |
| ZS | 17.230 | $289.85 | 5.0% |
| ADBE | 24.051 | $207.25 | 5.0% |
| PG | 28.417 | $175.35 | 5.0% |
| CL | 52.001 | $95.72 | 5.0% |
| INTU | 17.774 | $279.92 | 5.0% |
| ISRG | 11.379 | $436.40 | 5.0% |
| MS | 29.549 | $167.95 | 5.0% |
| ON | 71.712 | $69.19 | 5.0% |
| QBTS | 558.649 | $8.72 | 4.9% |
| AXP | 15.623 | $306.86 | 4.8% |
| ETN | 14.200 | $336.07 | 4.8% |
| RKLB | 87.264 | $54.21 | 4.8% |
| TMO | 6.455 | $727.25 | 4.7% |
| MDLZ | 69.573 | $64.32 | 4.5% |
| PFE | 102.161 | $26.72 | 2.7% |
| ASTS | 95.651 | $26.50 | 2.5% |
| CRM | 3.326 | $156.03 | 0.5% |
| KO | 3.880 | $94.86 | 0.4% |

## Orders queued for next open

none
