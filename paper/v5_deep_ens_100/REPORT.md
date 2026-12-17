# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $99,148.55 (-0.85%)** | Cash $507.18

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.9% | -7.7% | 17.7% | -0.44 | -0.68 | -7.3% | -1.04 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 614.038 | $81.50 | 50.5% |
| SO | 30.828 | $90.74 | 2.8% |
| DDOG | 13.848 | $186.30 | 2.6% |
| REGN | 2.501 | $1,022.52 | 2.6% |
| ON | 39.384 | $64.65 | 2.6% |
| TMO | 3.630 | $698.45 | 2.6% |
| NKE | 73.159 | $33.59 | 2.5% |
| VRTX | 4.728 | $516.94 | 2.5% |
| MS | 15.134 | $161.36 | 2.5% |
| BKNG | 16.702 | $146.09 | 2.5% |
| GD | 6.746 | $358.98 | 2.4% |
| LULU | 26.606 | $90.50 | 2.4% |
| AMGN | 5.137 | $466.91 | 2.4% |
| HON | 10.956 | $215.94 | 2.4% |
| UNP | 8.260 | $275.75 | 2.3% |
| PFE | 88.109 | $25.50 | 2.3% |
| ZS | 8.543 | $262.15 | 2.3% |
| ADBE | 10.164 | $201.28 | 2.1% |
| RGTI | 193.368 | $10.42 | 2.0% |
| DE | 2.822 | $604.01 | 1.7% |
| COP | 11.410 | $123.54 | 1.4% |
| MDLZ | 16.076 | $62.59 | 1.0% |
| ISRG | 2.045 | $407.17 | 0.8% |
| BLK | 0.394 | $1,082.60 | 0.4% |

## Orders queued for next open

none
