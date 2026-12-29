# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $101,143.00 (+1.14%)** | Cash $245.32

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.1% | 8.8% | 16.3% | 0.58 | 0.87 | -7.3% | 1.20 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.8% | 0.98 | 1.72 | -10.9% | 2.64 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 52.888 | $99.08 | 5.2% |
| NKE | 153.435 | $33.69 | 5.1% |
| SO | 54.121 | $94.43 | 5.1% |
| TMO | 7.018 | $727.25 | 5.0% |
| HON | 21.710 | $234.90 | 5.0% |
| ZS | 17.516 | $289.85 | 5.0% |
| GD | 13.319 | $380.61 | 5.0% |
| LMT | 8.127 | $623.61 | 5.0% |
| ADBE | 24.451 | $207.25 | 5.0% |
| MELI | 3.335 | $1,515.59 | 5.0% |
| ISRG | 11.568 | $436.40 | 5.0% |
| MS | 30.040 | $167.95 | 5.0% |
| ON | 72.904 | $69.19 | 5.0% |
| VRTX | 9.652 | $522.51 | 5.0% |
| REGN | 4.839 | $1,040.00 | 5.0% |
| QBTS | 567.933 | $8.72 | 4.9% |
| PFE | 177.288 | $26.72 | 4.7% |
| ASTS | 177.429 | $26.50 | 4.6% |
| DE | 5.346 | $639.28 | 3.4% |
| GS | 3.274 | $817.37 | 2.6% |
| MDLZ | 32.394 | $64.32 | 2.1% |
| DDOG | 8.629 | $194.53 | 1.7% |
| RGTI | 36.971 | $10.23 | 0.4% |

## Orders queued for next open

none
