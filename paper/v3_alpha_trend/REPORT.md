# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $99,374.27 (-0.63%)** | Cash $-17.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.6% | -4.4% | 22.3% | -0.09 | -0.11 | -6.7% | -0.66 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 54.569 | $97.78 | 5.4% |
| PANW | 10.486 | $507.71 | 5.4% |
| ZS | 18.073 | $293.71 | 5.3% |
| NKE | 158.314 | $33.42 | 5.3% |
| QBTS | 585.992 | $8.99 | 5.3% |
| LMT | 8.385 | $627.32 | 5.3% |
| PFE | 197.026 | $26.67 | 5.3% |
| SO | 55.842 | $94.09 | 5.3% |
| REGN | 4.993 | $1,048.05 | 5.3% |
| GD | 13.743 | $380.47 | 5.3% |
| HON | 22.131 | $236.18 | 5.3% |
| VRTX | 9.959 | $522.24 | 5.2% |
| DE | 8.173 | $636.11 | 5.2% |
| RGTI | 489.792 | $10.56 | 5.2% |
| MS | 30.995 | $166.79 | 5.2% |
| MELI | 3.441 | $1,493.68 | 5.2% |
| BKNG | 34.273 | $149.19 | 5.1% |
| ON | 75.222 | $67.55 | 5.1% |
| TJX | 32.775 | $141.18 | 4.7% |
| ADBE | 3.439 | $205.01 | 0.7% |

## Orders queued for next open

none
