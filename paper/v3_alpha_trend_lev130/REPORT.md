# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $106,679.31 (+6.68%)** | Cash $1,079.79

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 6.7% | 66.4% | 25.2% | 2.10 | 3.81 | -8.7% | 7.59 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 463.989 | $81.08 | 35.3% |
| GD | 11.312 | $379.17 | 4.0% |
| LMT | 6.525 | $620.56 | 3.8% |
| PANW | 7.922 | $496.60 | 3.7% |
| ON | 53.694 | $69.32 | 3.5% |
| LULU | 37.595 | $95.47 | 3.4% |
| MELI | 2.360 | $1,517.36 | 3.4% |
| REGN | 3.410 | $1,043.34 | 3.3% |
| TJX | 24.916 | $138.94 | 3.2% |
| MS | 20.633 | $167.72 | 3.2% |
| BKNG | 22.771 | $151.22 | 3.2% |
| HON | 14.850 | $231.82 | 3.2% |
| SO | 36.460 | $93.43 | 3.2% |
| VRTX | 6.445 | $522.31 | 3.2% |
| ZS | 11.648 | $287.24 | 3.1% |
| NKE | 99.741 | $33.01 | 3.1% |
| QBTS | 361.497 | $8.97 | 3.0% |
| RGTI | 260.436 | $10.66 | 2.6% |
| DDOG | 13.572 | $195.20 | 2.5% |
| PFE | 90.490 | $26.45 | 2.2% |
| GS | 2.138 | $815.61 | 1.6% |
| DE | 1.817 | $638.08 | 1.1% |
| ADBE | 0.367 | $205.06 | 0.1% |

## Orders queued for next open

LULU 6.5%, PANW 6.5%, GD 6.5%, ZS 6.5%, QBTS 6.5%, MELI 6.5%, LMT 6.5%, VRTX 6.5%, NKE 6.5%, REGN 6.5%, MS 6.5%, ON 6.5%, AMD 6.5%, HON 6.5%, RGTI 6.5%, DE 6.5%, PFE 6.5%, BKNG 6.5%, SO 6.5%, TJX 5.6%, ADBE 0.9%
