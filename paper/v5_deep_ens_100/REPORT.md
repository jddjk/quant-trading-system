# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $101,673.26 (+1.67%)** | Cash $245.32

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 13.5% | 16.5% | 0.82 | 1.21 | -7.3% | 1.84 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QBTS | 567.933 | $9.18 | 5.1% |
| ADBE | 24.451 | $209.30 | 5.0% |
| TMO | 7.018 | $728.27 | 5.0% |
| SO | 54.121 | $94.38 | 5.0% |
| NKE | 153.435 | $33.29 | 5.0% |
| MELI | 3.335 | $1,529.80 | 5.0% |
| HON | 21.710 | $234.48 | 5.0% |
| LULU | 52.888 | $96.18 | 5.0% |
| GD | 13.319 | $381.32 | 5.0% |
| REGN | 4.839 | $1,049.51 | 5.0% |
| LMT | 8.127 | $624.79 | 5.0% |
| VRTX | 9.652 | $525.41 | 5.0% |
| ISRG | 11.568 | $438.28 | 5.0% |
| ZS | 17.516 | $289.42 | 5.0% |
| MS | 30.040 | $168.66 | 5.0% |
| ON | 72.904 | $68.99 | 4.9% |
| ASTS | 177.429 | $27.83 | 4.9% |
| PFE | 177.288 | $26.71 | 4.7% |
| DE | 5.346 | $641.24 | 3.4% |
| GS | 3.274 | $819.19 | 2.6% |
| MDLZ | 32.394 | $63.89 | 2.0% |
| DDOG | 8.629 | $196.83 | 1.7% |
| RGTI | 36.971 | $10.78 | 0.4% |

## Orders queued for next open

none
