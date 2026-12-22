# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $101,046.34 (+1.05%)** | Cash $440.23

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.0% | 9.1% | 17.2% | 0.61 | 0.93 | -7.3% | 1.24 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.8%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 621.808 | $81.05 | 49.9% |
| LMT | 4.898 | $609.81 | 3.0% |
| SO | 30.828 | $92.14 | 2.8% |
| ON | 39.384 | $71.07 | 2.8% |
| TMO | 3.630 | $721.57 | 2.6% |
| ISRG | 6.029 | $429.90 | 2.6% |
| REGN | 2.501 | $1,029.86 | 2.5% |
| MELI | 1.721 | $1,488.75 | 2.5% |
| MS | 15.134 | $168.40 | 2.5% |
| GD | 6.746 | $374.88 | 2.5% |
| HON | 10.956 | $229.60 | 2.5% |
| VRTX | 4.728 | $524.14 | 2.5% |
| ZS | 8.543 | $286.19 | 2.4% |
| QBTS | 232.062 | $10.49 | 2.4% |
| LULU | 26.606 | $89.94 | 2.4% |
| NKE | 73.159 | $32.39 | 2.3% |
| PFE | 88.109 | $26.11 | 2.3% |
| ADBE | 10.164 | $202.61 | 2.0% |
| DE | 2.822 | $627.04 | 1.8% |
| GS | 1.631 | $820.70 | 1.3% |
| DDOG | 5.668 | $204.14 | 1.1% |
| MDLZ | 16.076 | $62.71 | 1.0% |
| AMGN | 2.051 | $470.13 | 1.0% |
| RGTI | 36.971 | $12.78 | 0.5% |
| COP | 3.409 | $132.37 | 0.4% |

## Orders queued for next open

none
