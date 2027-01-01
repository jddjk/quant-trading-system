# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $93,339.12 (-6.66%)** | Cash $-17.98

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.7% | -38.3% | 35.5% | -1.20 | -1.52 | -11.7% | -3.26 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.4%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| ZS | 17.230 | $304.39 | 5.6% |
| LULU | 52.023 | $97.86 | 5.5% |
| DUK | 38.896 | $127.99 | 5.3% |
| SO | 53.236 | $93.27 | 5.3% |
| PG | 28.417 | $173.85 | 5.3% |
| QBTS | 558.649 | $8.81 | 5.3% |
| NKE | 150.927 | $32.47 | 5.3% |
| INTU | 17.774 | $275.70 | 5.2% |
| CL | 52.001 | $94.20 | 5.2% |
| ISRG | 11.379 | $429.76 | 5.2% |
| MS | 29.549 | $164.37 | 5.2% |
| ADBE | 24.051 | $201.79 | 5.2% |
| ON | 71.712 | $66.52 | 5.1% |
| AXP | 15.623 | $301.47 | 5.0% |
| ETN | 14.200 | $331.14 | 5.0% |
| TMO | 6.455 | $724.79 | 5.0% |
| RKLB | 87.264 | $53.46 | 5.0% |
| MDLZ | 69.573 | $63.17 | 4.7% |
| PFE | 102.161 | $26.55 | 2.9% |
| ASTS | 95.651 | $25.19 | 2.6% |
| CRM | 3.326 | $152.95 | 0.5% |
| KO | 3.880 | $94.11 | 0.4% |

## Orders queued for next open

SHY 50.0%, ISRG 2.6%, NKE 2.5%, MS 2.5%, LULU 2.5%, ON 2.5%, ADBE 2.5%, INTU 2.5%, QBTS 2.5%, RKLB 2.5%, ASTS 2.5%, ETN 2.5%, PG 2.5%, ZS 2.5%, MELI 2.5%, CRM 2.5%, DUK 2.5%, AXP 2.5%, DDOG 2.5%, CL 2.5%, QCOM 1.0%, RGTI 0.9%, SO 0.5%
