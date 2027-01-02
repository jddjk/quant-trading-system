# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $102,931.61 (+2.93%)** | Cash $374.37

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.9% | 21.7% | 17.6% | 1.26 | 2.28 | -6.7% | 3.23 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 637.872 | $80.92 | 50.1% |
| REGN | 3.046 | $1,026.73 | 3.0% |
| GD | 7.991 | $380.81 | 3.0% |
| QBTS | 327.727 | $8.45 | 2.7% |
| LULU | 26.679 | $98.66 | 2.6% |
| MELI | 1.769 | $1,478.85 | 2.5% |
| NKE | 80.378 | $32.44 | 2.5% |
| VRTX | 5.033 | $512.51 | 2.5% |
| PFE | 97.643 | $26.41 | 2.5% |
| MS | 15.772 | $163.47 | 2.5% |
| AMD | 5.509 | $466.37 | 2.5% |
| ON | 39.220 | $65.46 | 2.5% |
| LMT | 4.074 | $628.87 | 2.5% |
| ZS | 8.466 | $301.12 | 2.5% |
| DE | 4.139 | $615.51 | 2.5% |
| HON | 11.160 | $227.27 | 2.5% |
| ADBE | 12.508 | $202.20 | 2.5% |
| PANW | 4.914 | $514.17 | 2.5% |
| RGTI | 251.245 | $9.90 | 2.4% |
| TJX | 16.287 | $138.42 | 2.2% |
| BKNG | 8.802 | $145.33 | 1.2% |

## Orders queued for next open

SHY 50.0%, REGN 3.2%, GD 3.0%, NKE 2.5%, LULU 2.5%, MS 2.5%, ZS 2.5%, PANW 2.5%, VRTX 2.5%, LMT 2.5%, QBTS 2.5%, COP 2.5%, DE 2.5%, PFE 2.5%, HON 2.5%, TMO 2.5%, GILD 2.5%, ON 2.5%, ADBE 2.5%, MU 1.4%, MELI 1.4%, AMD 1.0%
