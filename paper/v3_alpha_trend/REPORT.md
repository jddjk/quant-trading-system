# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $104,960.62 (+4.96%)** | Cash $-17.92

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 5.0% | 44.7% | 18.2% | 2.03 | 3.56 | -6.7% | 6.63 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QBTS | 585.992 | $9.18 | 5.1% |
| RGTI | 489.792 | $10.78 | 5.0% |
| SO | 55.842 | $94.38 | 5.0% |
| NKE | 158.314 | $33.29 | 5.0% |
| MELI | 3.441 | $1,529.80 | 5.0% |
| PFE | 197.026 | $26.71 | 5.0% |
| PANW | 10.486 | $500.95 | 5.0% |
| LULU | 54.569 | $96.18 | 5.0% |
| BKNG | 34.273 | $153.00 | 5.0% |
| DE | 8.173 | $641.24 | 5.0% |
| GD | 13.743 | $381.32 | 5.0% |
| REGN | 4.993 | $1,049.51 | 5.0% |
| LMT | 8.385 | $624.79 | 5.0% |
| VRTX | 9.959 | $525.41 | 5.0% |
| ZS | 18.073 | $289.42 | 5.0% |
| MS | 30.995 | $168.66 | 5.0% |
| ON | 75.222 | $68.99 | 4.9% |
| HON | 22.131 | $234.48 | 4.9% |
| AMD | 10.772 | $481.10 | 4.9% |
| TJX | 32.775 | $139.58 | 4.4% |
| ADBE | 3.439 | $209.30 | 0.7% |

## Orders queued for next open

none
