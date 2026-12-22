# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $107,284.14 (+7.28%)** | Cash $1,079.79

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 7.3% | 80.5% | 25.9% | 2.37 | 4.28 | -8.7% | 9.21 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 463.989 | $81.05 | 35.1% |
| GD | 11.312 | $374.88 | 4.0% |
| LMT | 6.525 | $609.81 | 3.7% |
| PANW | 7.922 | $493.26 | 3.6% |
| ON | 53.694 | $71.07 | 3.6% |
| QBTS | 361.497 | $10.49 | 3.5% |
| MELI | 2.360 | $1,488.75 | 3.3% |
| REGN | 3.410 | $1,029.86 | 3.3% |
| MS | 20.633 | $168.40 | 3.2% |
| BKNG | 22.771 | $151.25 | 3.2% |
| HON | 14.850 | $229.60 | 3.2% |
| TJX | 24.916 | $136.33 | 3.2% |
| LULU | 37.595 | $89.94 | 3.2% |
| VRTX | 6.445 | $524.14 | 3.1% |
| SO | 36.460 | $92.14 | 3.1% |
| ZS | 11.648 | $286.19 | 3.1% |
| RGTI | 260.436 | $12.78 | 3.1% |
| NKE | 99.741 | $32.39 | 3.0% |
| DDOG | 13.572 | $204.14 | 2.6% |
| PFE | 90.490 | $26.11 | 2.2% |
| GS | 2.138 | $820.70 | 1.6% |
| DE | 1.817 | $627.04 | 1.1% |
| ADBE | 0.367 | $202.61 | 0.1% |

## Orders queued for next open

none
