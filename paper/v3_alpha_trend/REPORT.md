# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $104,503.32 (+4.50%)** | Cash $-17.92

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.5% | 38.6% | 18.0% | 1.83 | 3.24 | -6.7% | 5.73 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.6% | 0.99 | 1.73 | -10.8% | 2.66 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 54.569 | $99.08 | 5.2% |
| NKE | 158.314 | $33.69 | 5.1% |
| SO | 55.842 | $94.43 | 5.0% |
| PFE | 197.026 | $26.72 | 5.0% |
| PANW | 10.486 | $500.11 | 5.0% |
| ZS | 18.073 | $289.85 | 5.0% |
| GD | 13.743 | $380.61 | 5.0% |
| LMT | 8.385 | $623.61 | 5.0% |
| DE | 8.173 | $639.28 | 5.0% |
| AMD | 10.772 | $484.13 | 5.0% |
| MELI | 3.441 | $1,515.59 | 5.0% |
| MS | 30.995 | $167.95 | 5.0% |
| ON | 75.222 | $69.19 | 5.0% |
| VRTX | 9.959 | $522.51 | 5.0% |
| HON | 22.131 | $234.90 | 5.0% |
| BKNG | 34.273 | $151.58 | 5.0% |
| REGN | 4.993 | $1,040.00 | 5.0% |
| QBTS | 585.992 | $8.72 | 4.9% |
| RGTI | 489.792 | $10.23 | 4.8% |
| TJX | 32.775 | $140.74 | 4.4% |
| ADBE | 3.439 | $207.25 | 0.7% |

## Orders queued for next open

none
