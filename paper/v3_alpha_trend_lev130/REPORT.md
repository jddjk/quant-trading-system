# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $100,113.17 (+0.11%)** | Cash $-32,097.12

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.1% | 0.8% | 30.0% | 0.17 | 0.22 | -8.7% | 0.09 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 85.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 72.587 | $97.78 | 7.1% |
| PANW | 13.949 | $507.71 | 7.1% |
| ZS | 24.040 | $293.71 | 7.1% |
| NKE | 210.586 | $33.42 | 7.0% |
| HON | 29.796 | $236.18 | 7.0% |
| QBTS | 779.476 | $8.99 | 7.0% |
| LMT | 11.154 | $627.32 | 7.0% |
| PFE | 262.080 | $26.67 | 7.0% |
| SO | 74.279 | $94.09 | 7.0% |
| REGN | 6.641 | $1,048.05 | 7.0% |
| GD | 18.281 | $380.47 | 6.9% |
| VRTX | 13.247 | $522.24 | 6.9% |
| DE | 10.872 | $636.11 | 6.9% |
| RGTI | 651.513 | $10.56 | 6.9% |
| MS | 41.230 | $166.79 | 6.9% |
| MELI | 4.577 | $1,493.68 | 6.8% |
| BKNG | 45.590 | $149.19 | 6.8% |
| ON | 100.060 | $67.55 | 6.8% |
| TJX | 43.129 | $141.18 | 6.1% |
| ADBE | 4.487 | $205.01 | 0.9% |

## Orders queued for next open

REGN 8.0%, QBTS 7.2%, ASTS 7.2%, ZS 6.5%, RGTI 6.5%, PANW 6.5%, VRTX 6.5%, NKE 6.5%, LULU 6.5%, MS 6.5%, LMT 6.5%, DE 6.5%, GD 6.5%, ON 6.5%, PFE 6.5%, HON 6.5%, MELI 6.5%, ADBE 6.5%, TJX 6.0%, BKNG 4.1%
