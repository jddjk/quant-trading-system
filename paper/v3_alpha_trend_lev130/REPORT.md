# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $106,456.12 (+6.46%)** | Cash $1,079.79

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 6.5% | 66.3% | 25.6% | 2.07 | 3.82 | -8.7% | 7.58 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 463.989 | $81.07 | 35.3% |
| GD | 11.312 | $378.31 | 4.0% |
| LMT | 6.525 | $614.74 | 3.8% |
| PANW | 7.922 | $492.88 | 3.7% |
| ON | 53.694 | $68.06 | 3.4% |
| MELI | 2.360 | $1,508.90 | 3.3% |
| REGN | 3.410 | $1,032.19 | 3.3% |
| BKNG | 22.771 | $152.83 | 3.3% |
| MS | 20.633 | $167.29 | 3.2% |
| LULU | 37.595 | $91.71 | 3.2% |
| TJX | 24.916 | $137.51 | 3.2% |
| HON | 14.850 | $229.11 | 3.2% |
| QBTS | 361.497 | $9.38 | 3.2% |
| SO | 36.460 | $92.81 | 3.2% |
| VRTX | 6.445 | $517.44 | 3.1% |
| ZS | 11.648 | $282.74 | 3.1% |
| NKE | 99.741 | $32.62 | 3.1% |
| RGTI | 260.436 | $11.39 | 2.8% |
| DDOG | 13.572 | $196.45 | 2.5% |
| PFE | 90.490 | $26.27 | 2.2% |
| GS | 2.138 | $811.48 | 1.6% |
| DE | 1.817 | $630.77 | 1.1% |
| ADBE | 0.367 | $205.89 | 0.1% |

## Orders queued for next open

none
