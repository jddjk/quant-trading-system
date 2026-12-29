# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $106,942.72 (+6.94%)** | Cash $-32,089.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 6.9% | 64.5% | 24.6% | 2.09 | 3.77 | -8.7% | 7.37 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.8% | 0.98 | 1.72 | -10.9% | 2.64 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 85.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 72.587 | $99.08 | 6.7% |
| NKE | 210.586 | $33.69 | 6.6% |
| SO | 74.279 | $94.43 | 6.6% |
| PFE | 262.080 | $26.72 | 6.5% |
| HON | 29.796 | $234.90 | 6.5% |
| PANW | 13.949 | $500.11 | 6.5% |
| ZS | 24.040 | $289.85 | 6.5% |
| GD | 18.281 | $380.61 | 6.5% |
| LMT | 11.154 | $623.61 | 6.5% |
| DE | 10.872 | $639.28 | 6.5% |
| AMD | 14.329 | $484.13 | 6.5% |
| MELI | 4.577 | $1,515.59 | 6.5% |
| MS | 41.230 | $167.95 | 6.5% |
| ON | 100.060 | $69.19 | 6.5% |
| VRTX | 13.247 | $522.51 | 6.5% |
| BKNG | 45.590 | $151.58 | 6.5% |
| REGN | 6.641 | $1,040.00 | 6.5% |
| QBTS | 779.476 | $8.72 | 6.4% |
| RGTI | 651.513 | $10.23 | 6.2% |
| TJX | 43.129 | $140.74 | 5.7% |
| ADBE | 4.487 | $207.25 | 0.9% |

## Orders queued for next open

none
