# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $103,537.54 (+3.54%)** | Cash $249.79

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.5% | 38.3% | 26.5% | 1.27 | 2.34 | -8.7% | 4.38 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.5%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 448.112 | $81.50 | 35.3% |
| RGTI | 386.389 | $10.42 | 3.9% |
| LMT | 6.525 | $578.30 | 3.6% |
| PANW | 7.922 | $455.27 | 3.5% |
| DDOG | 18.880 | $186.30 | 3.4% |
| REGN | 3.410 | $1,022.52 | 3.4% |
| TJX | 24.916 | $139.82 | 3.4% |
| ON | 53.694 | $64.65 | 3.4% |
| LULU | 37.595 | $90.50 | 3.3% |
| NKE | 99.741 | $33.59 | 3.2% |
| MELI | 2.360 | $1,418.38 | 3.2% |
| VRTX | 6.445 | $516.94 | 3.2% |
| MS | 20.633 | $161.36 | 3.2% |
| BKNG | 22.771 | $146.09 | 3.2% |
| SO | 36.460 | $90.74 | 3.2% |
| GD | 9.075 | $358.98 | 3.1% |
| HON | 14.850 | $215.94 | 3.1% |
| QBTS | 361.497 | $8.69 | 3.0% |
| ZS | 11.648 | $262.15 | 2.9% |
| PFE | 90.490 | $25.50 | 2.2% |
| GS | 2.138 | $792.94 | 1.6% |
| ADBE | 4.114 | $201.28 | 0.8% |
| TMO | 0.738 | $698.45 | 0.5% |

## Orders queued for next open

none
