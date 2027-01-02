# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $97,508.54 (-2.49%)** | Cash $35.70

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.5% | -15.8% | 31.5% | -0.35 | -0.52 | -8.7% | -1.81 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.4%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 603.762 | $80.92 | 50.1% |
| LULU | 25.253 | $98.66 | 2.6% |
| MELI | 1.674 | $1,478.85 | 2.5% |
| NKE | 76.080 | $32.44 | 2.5% |
| ADBE | 12.154 | $202.20 | 2.5% |
| CRM | 16.033 | $152.53 | 2.5% |
| MS | 14.928 | $163.47 | 2.5% |
| DUK | 19.199 | $127.08 | 2.5% |
| INTU | 8.867 | $274.99 | 2.5% |
| ISRG | 5.663 | $430.44 | 2.5% |
| PG | 14.118 | $172.63 | 2.5% |
| ON | 37.123 | $65.46 | 2.5% |
| ZS | 8.014 | $301.12 | 2.5% |
| ETN | 7.421 | $324.49 | 2.5% |
| HON | 10.563 | $227.27 | 2.5% |
| RKLB | 46.115 | $51.95 | 2.5% |
| QBTS | 282.383 | $8.45 | 2.4% |
| ASTS | 95.651 | $24.83 | 2.4% |
| AXP | 7.812 | $298.79 | 2.4% |
| DDOG | 11.528 | $200.73 | 2.4% |
| CL | 16.058 | $94.06 | 1.5% |
| RGTI | 56.422 | $9.90 | 0.6% |
| QCOM | 3.527 | $158.28 | 0.6% |

## Orders queued for next open

SHY 50.0%, NKE 2.5%, LULU 2.5%, ADBE 2.5%, INTU 2.5%, ON 2.5%, CRM 2.5%, MELI 2.5%, QBTS 2.5%, MS 2.5%, ASTS 2.5%, RKLB 2.5%, BKNG 2.5%, KLAC 2.5%, AXP 2.5%, DDOG 2.5%, PG 2.5%, ETN 2.5%, HON 2.5%, MCHP 1.6%, RGTI 1.5%, QCOM 1.3%, ISRG 0.7%
