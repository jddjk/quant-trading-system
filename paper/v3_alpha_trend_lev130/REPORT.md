# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $107,132.05 (+7.13%)** | Cash $249.79

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 7.1% | 82.0% | 26.3% | 2.43 | 4.49 | -8.7% | 9.37 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 448.112 | $81.11 | 33.9% |
| RGTI | 386.389 | $13.21 | 4.8% |
| LMT | 6.525 | $601.16 | 3.7% |
| PANW | 7.922 | $487.45 | 3.6% |
| ON | 53.694 | $71.80 | 3.6% |
| DDOG | 18.880 | $203.12 | 3.6% |
| QBTS | 361.497 | $10.42 | 3.5% |
| REGN | 3.410 | $1,029.90 | 3.3% |
| BKNG | 22.771 | $153.22 | 3.3% |
| TJX | 24.916 | $140.01 | 3.3% |
| MS | 20.633 | $168.21 | 3.2% |
| MELI | 2.360 | $1,456.64 | 3.2% |
| LULU | 37.595 | $90.66 | 3.2% |
| VRTX | 6.445 | $524.96 | 3.2% |
| HON | 14.850 | $227.50 | 3.2% |
| SO | 36.460 | $91.78 | 3.1% |
| GD | 9.075 | $367.42 | 3.1% |
| ZS | 11.648 | $284.45 | 3.1% |
| NKE | 99.741 | $31.75 | 3.0% |
| PFE | 90.490 | $25.79 | 2.2% |
| GS | 2.138 | $822.92 | 1.6% |
| ADBE | 4.114 | $205.09 | 0.8% |
| TMO | 0.738 | $712.39 | 0.5% |

## Orders queued for next open

SHY 35.0%, LMT 4.0%, GD 3.9%, QBTS 3.8%, LULU 3.6%, PANW 3.3%, ZS 3.3%, NKE 3.3%, RGTI 3.3%, MELI 3.3%, VRTX 3.3%, REGN 3.3%, SO 3.3%, MS 3.3%, ON 3.3%, BKNG 3.3%, HON 3.2%, TJX 3.2%, DDOG 2.6%, PFE 2.2%, GS 1.6%, DE 1.1%, ADBE 0.1%
