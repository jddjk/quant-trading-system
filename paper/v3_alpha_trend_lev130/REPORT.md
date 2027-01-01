# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $nan (+nan%)** | Cash $nan

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.1% | 0.8% | 29.6% | 0.16 | 0.20 | -8.7% | 0.09 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 86.5%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| REGN | nan | $1,038.25 | nan% |
| LULU | nan | $97.86 | nan% |
| PFE | nan | $26.55 | nan% |
| QBTS | nan | $8.81 | nan% |
| BKNG | nan | $146.78 | nan% |
| GD | nan | $382.86 | nan% |
| NKE | nan | $32.47 | nan% |
| RGTI | nan | $10.47 | nan% |
| VRTX | nan | $513.85 | nan% |
| ZS | nan | $304.39 | nan% |
| TJX | nan | $139.91 | nan% |
| SO | nan | $93.27 | nan% |
| ON | nan | $66.52 | nan% |
| MELI | nan | $1,465.02 | nan% |
| ADBE | nan | $201.79 | nan% |
| MS | nan | $164.37 | nan% |
| PANW | nan | $522.92 | nan% |
| LMT | nan | $634.31 | nan% |
| DE | nan | $627.68 | nan% |
| AMD | nan | $473.05 | nan% |
| ASTS | nan | $25.19 | nan% |

## Orders queued for next open

SHY 35.0%, REGN 4.0%, GD 3.9%, QBTS 3.6%, ZS 3.3%, NKE 3.3%, VRTX 3.3%, LULU 3.3%, PANW 3.3%, TMO 3.3%, COP 3.3%, LMT 3.3%, GILD 3.3%, DE 3.3%, ON 3.3%, MS 3.3%, NOC 3.3%, ADBE 3.3%, MU 3.2%, AMD 1.9%, RGTI 1.6%, ISRG 1.1%, MELI 0.3%
