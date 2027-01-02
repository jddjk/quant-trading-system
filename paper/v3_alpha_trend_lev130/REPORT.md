# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $104,912.99 (+4.91%)** | Cash $500.83

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.9% | 38.6% | 23.9% | 1.51 | 2.81 | -8.7% | 4.42 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 86.5%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 455.491 | $80.92 | 35.1% |
| REGN | 4.039 | $1,026.73 | 4.0% |
| GD | 10.598 | $380.81 | 3.8% |
| QBTS | 434.615 | $8.45 | 3.5% |
| LULU | 35.381 | $98.66 | 3.3% |
| MELI | 2.346 | $1,478.85 | 3.3% |
| NKE | 106.593 | $32.44 | 3.3% |
| VRTX | 6.675 | $512.51 | 3.3% |
| PFE | 129.489 | $26.41 | 3.3% |
| MS | 20.916 | $163.47 | 3.3% |
| AMD | 7.306 | $466.37 | 3.2% |
| ON | 52.012 | $65.46 | 3.2% |
| LMT | 5.403 | $628.87 | 3.2% |
| ZS | 11.228 | $301.12 | 3.2% |
| DE | 5.488 | $615.51 | 3.2% |
| HON | 14.800 | $227.27 | 3.2% |
| ADBE | 16.619 | $202.20 | 3.2% |
| PANW | 6.517 | $514.17 | 3.2% |
| RGTI | 333.188 | $9.90 | 3.1% |
| TJX | 21.458 | $138.42 | 2.8% |
| BKNG | 11.758 | $145.33 | 1.6% |

## Orders queued for next open

SHY 35.0%, REGN 4.1%, GD 3.9%, NKE 3.3%, LULU 3.3%, MS 3.3%, ZS 3.3%, PANW 3.3%, VRTX 3.3%, LMT 3.3%, QBTS 3.3%, COP 3.2%, DE 3.2%, PFE 3.2%, HON 3.2%, TMO 3.2%, GILD 3.2%, ON 3.2%, ADBE 3.2%, MU 1.9%, MELI 1.9%, AMD 1.3%
