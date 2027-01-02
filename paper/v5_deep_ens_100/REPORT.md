# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $99,316.31 (-0.68%)** | Cash $-16.97

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.7% | -4.6% | 15.9% | -0.11 | -0.18 | -7.3% | -0.62 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 615.008 | $80.92 | 50.1% |
| REGN | 2.836 | $1,026.73 | 2.9% |
| LULU | 25.723 | $98.66 | 2.6% |
| MELI | 1.705 | $1,478.85 | 2.5% |
| NKE | 77.497 | $32.44 | 2.5% |
| ADBE | 12.381 | $202.20 | 2.5% |
| ISRG | 5.800 | $430.44 | 2.5% |
| MS | 15.206 | $163.47 | 2.5% |
| GD | 6.527 | $380.81 | 2.5% |
| SO | 26.804 | $92.63 | 2.5% |
| ON | 37.814 | $65.46 | 2.5% |
| ASTS | 99.635 | $24.83 | 2.5% |
| VRTX | 4.821 | $512.51 | 2.5% |
| ZS | 8.163 | $301.12 | 2.5% |
| HON | 10.760 | $227.27 | 2.5% |
| QBTS | 287.642 | $8.45 | 2.4% |
| RGTI | 242.240 | $9.90 | 2.4% |
| PFE | 88.762 | $26.41 | 2.4% |
| DE | 2.682 | $615.51 | 1.7% |
| CRM | 10.246 | $152.53 | 1.6% |
| LMT | 2.412 | $628.87 | 1.5% |
| GS | 1.647 | $797.02 | 1.3% |
| DDOG | 5.420 | $200.73 | 1.1% |

## Orders queued for next open

SHY 50.0%, REGN 3.0%, NKE 2.5%, LULU 2.5%, MS 2.5%, ON 2.5%, QBTS 2.5%, ZS 2.5%, ADBE 2.5%, MELI 2.5%, HON 2.5%, GD 2.5%, DE 2.5%, PFE 2.5%, ASTS 2.5%, ISRG 2.5%, VRTX 2.4%, SO 2.3%, RGTI 2.1%, CRM 1.8%, DDOG 1.7%, GS 1.3%, BKNG 0.4%
