# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $98,734.24 (-1.27%)** | Cash $-17.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.3% | -8.5% | 22.1% | -0.30 | -0.38 | -6.7% | -1.27 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.8%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| ZS | 18.073 | $304.39 | 5.6% |
| PANW | 10.486 | $522.92 | 5.6% |
| LULU | 54.569 | $97.86 | 5.4% |
| LMT | 8.385 | $634.31 | 5.4% |
| GD | 13.743 | $382.86 | 5.3% |
| PFE | 197.026 | $26.55 | 5.3% |
| SO | 55.842 | $93.27 | 5.3% |
| REGN | 4.993 | $1,038.25 | 5.3% |
| QBTS | 585.992 | $8.81 | 5.2% |
| NKE | 158.314 | $32.47 | 5.2% |
| DE | 8.173 | $627.68 | 5.2% |
| RGTI | 489.792 | $10.47 | 5.2% |
| VRTX | 9.959 | $513.85 | 5.2% |
| AMD | 10.772 | $473.05 | 5.2% |
| MS | 30.995 | $164.37 | 5.2% |
| MELI | 3.441 | $1,465.02 | 5.1% |
| BKNG | 34.273 | $146.78 | 5.1% |
| ON | 75.222 | $66.52 | 5.1% |
| TJX | 32.775 | $139.91 | 4.6% |
| ADBE | 3.439 | $201.79 | 0.7% |

## Orders queued for next open

SHY 50.0%, REGN 3.1%, GD 3.0%, QBTS 2.8%, VRTX 2.5%, NKE 2.5%, MS 2.5%, DE 2.5%, LMT 2.5%, LULU 2.5%, PFE 2.5%, ZS 2.5%, PANW 2.5%, AMD 2.5%, MELI 2.5%, RGTI 2.5%, ON 2.5%, BKNG 2.5%, ADBE 2.5%, TJX 2.3%, ASTS 1.4%
