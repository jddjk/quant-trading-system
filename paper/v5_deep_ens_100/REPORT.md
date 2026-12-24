# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $100,720.31 (+0.72%)** | Cash $440.23

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.7% | 6.0% | 16.9% | 0.44 | 0.67 | -7.3% | 0.82 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 621.808 | $81.07 | 50.0% |
| LMT | 4.898 | $614.74 | 3.0% |
| SO | 30.828 | $92.81 | 2.8% |
| ON | 39.384 | $68.06 | 2.7% |
| TMO | 3.630 | $718.05 | 2.6% |
| ISRG | 6.029 | $431.72 | 2.6% |
| MELI | 1.721 | $1,508.90 | 2.6% |
| REGN | 2.501 | $1,032.19 | 2.6% |
| GD | 6.746 | $378.31 | 2.5% |
| MS | 15.134 | $167.29 | 2.5% |
| HON | 10.956 | $229.11 | 2.5% |
| VRTX | 4.728 | $517.44 | 2.4% |
| LULU | 26.606 | $91.71 | 2.4% |
| ZS | 8.543 | $282.74 | 2.4% |
| NKE | 73.159 | $32.62 | 2.4% |
| PFE | 88.109 | $26.27 | 2.3% |
| QBTS | 232.062 | $9.38 | 2.2% |
| ADBE | 10.164 | $205.89 | 2.1% |
| DE | 2.822 | $630.77 | 1.8% |
| GS | 1.631 | $811.48 | 1.3% |
| DDOG | 5.668 | $196.45 | 1.1% |
| MDLZ | 16.076 | $62.66 | 1.0% |
| AMGN | 2.051 | $466.96 | 1.0% |
| COP | 3.409 | $135.24 | 0.5% |
| RGTI | 36.971 | $11.39 | 0.4% |

## Orders queued for next open

none
