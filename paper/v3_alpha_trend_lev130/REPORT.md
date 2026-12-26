# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $107,558.61 (+7.56%)** | Cash $-32,082.31

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 7.6% | 74.4% | 24.9% | 2.29 | 4.10 | -8.7% | 8.51 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 85.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QBTS | 779.476 | $9.18 | 6.7% |
| RGTI | 651.513 | $10.78 | 6.5% |
| SO | 74.279 | $94.38 | 6.5% |
| NKE | 210.586 | $33.29 | 6.5% |
| MELI | 4.577 | $1,529.80 | 6.5% |
| PFE | 262.080 | $26.71 | 6.5% |
| PANW | 13.949 | $500.95 | 6.5% |
| HON | 29.796 | $234.48 | 6.5% |
| LULU | 72.587 | $96.18 | 6.5% |
| BKNG | 45.590 | $153.00 | 6.5% |
| DE | 10.872 | $641.24 | 6.5% |
| GD | 18.281 | $381.32 | 6.5% |
| REGN | 6.641 | $1,049.51 | 6.5% |
| LMT | 11.154 | $624.79 | 6.5% |
| VRTX | 13.247 | $525.41 | 6.5% |
| ZS | 24.040 | $289.42 | 6.5% |
| MS | 41.230 | $168.66 | 6.5% |
| ON | 100.060 | $68.99 | 6.4% |
| AMD | 14.329 | $481.10 | 6.4% |
| TJX | 43.129 | $139.58 | 5.6% |
| ADBE | 4.487 | $209.30 | 0.9% |

## Orders queued for next open

none
