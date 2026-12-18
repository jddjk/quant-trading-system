# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $105,458.14 (+5.46%)** | Cash $249.79

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 5.5% | 61.3% | 26.5% | 1.89 | 3.49 | -8.7% | 7.01 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 448.112 | $81.36 | 34.6% |
| RGTI | 386.389 | $11.25 | 4.1% |
| LMT | 6.525 | $582.65 | 3.6% |
| ON | 53.694 | $70.80 | 3.6% |
| DDOG | 18.880 | $201.23 | 3.6% |
| PANW | 7.922 | $465.99 | 3.5% |
| REGN | 3.410 | $1,023.72 | 3.3% |
| LULU | 37.595 | $92.37 | 3.3% |
| MS | 20.633 | $167.80 | 3.3% |
| TJX | 24.916 | $138.80 | 3.3% |
| MELI | 2.360 | $1,445.32 | 3.2% |
| VRTX | 6.445 | $528.35 | 3.2% |
| NKE | 99.741 | $34.01 | 3.2% |
| BKNG | 22.771 | $148.21 | 3.2% |
| QBTS | 361.497 | $9.32 | 3.2% |
| SO | 36.460 | $91.70 | 3.2% |
| HON | 14.850 | $221.11 | 3.1% |
| GD | 9.075 | $359.28 | 3.1% |
| ZS | 11.648 | $268.91 | 3.0% |
| PFE | 90.490 | $26.01 | 2.2% |
| GS | 2.138 | $814.51 | 1.7% |
| ADBE | 4.114 | $202.45 | 0.8% |
| TMO | 0.738 | $712.05 | 0.5% |

## Orders queued for next open

none
