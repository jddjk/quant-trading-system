# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $99,315.28 (-0.68%)** | Cash $-17.97

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.7% | -4.8% | 32.2% | 0.00 | 0.00 | -8.7% | -0.55 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 52.023 | $97.78 | 5.1% |
| ZS | 17.230 | $293.71 | 5.1% |
| NKE | 150.927 | $33.42 | 5.1% |
| HON | 21.355 | $236.18 | 5.1% |
| QBTS | 558.649 | $8.99 | 5.1% |
| DUK | 38.896 | $128.91 | 5.0% |
| SO | 53.236 | $94.09 | 5.0% |
| PG | 28.417 | $175.31 | 5.0% |
| CL | 52.001 | $95.80 | 5.0% |
| INTU | 17.774 | $277.85 | 5.0% |
| ADBE | 24.051 | $205.01 | 5.0% |
| MS | 29.549 | $166.79 | 5.0% |
| ISRG | 11.379 | $432.49 | 5.0% |
| ON | 71.712 | $67.55 | 4.9% |
| AXP | 15.623 | $305.86 | 4.8% |
| ETN | 14.200 | $333.16 | 4.8% |
| TMO | 6.455 | $729.65 | 4.7% |
| RKLB | 87.264 | $53.67 | 4.7% |
| MDLZ | 69.573 | $64.40 | 4.5% |
| PFE | 102.161 | $26.67 | 2.7% |
| ASTS | 95.651 | $26.47 | 2.5% |
| CRM | 3.326 | $156.29 | 0.5% |
| KO | 3.880 | $94.70 | 0.4% |

## Orders queued for next open

none
