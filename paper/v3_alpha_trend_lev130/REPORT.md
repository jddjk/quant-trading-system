# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $101,854.18 (+1.85%)** | Cash $-30,038.39

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.9% | 912.4% | 40.2% | 7.68 | nan | -0.9% | 1070.93 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SNOW | 26.850 | $295.76 | 7.8% |
| UNP | 25.736 | $300.62 | 7.6% |
| PANW | 23.269 | $326.36 | 7.5% |
| ZS | 38.599 | $194.92 | 7.4% |
| COP | 55.296 | $135.59 | 7.4% |
| LULU | 65.873 | $110.37 | 7.1% |
| QBTS | 680.928 | $10.48 | 7.0% |
| ADBE | 29.871 | $236.70 | 6.9% |
| ON | 101.515 | $69.61 | 6.9% |
| LMT | 11.353 | $603.12 | 6.7% |
| TMO | 9.296 | $718.20 | 6.6% |
| META | 10.300 | $641.39 | 6.5% |
| JNJ | 23.381 | $280.78 | 6.4% |
| CL | 66.838 | $98.09 | 6.4% |
| DDOG | 36.417 | $178.40 | 6.4% |
| MRK | 43.809 | $148.05 | 6.4% |
| REGN | 7.047 | $916.06 | 6.3% |
| MU | 8.067 | $725.11 | 5.7% |
| NEE | 67.426 | $86.27 | 5.7% |
| ETN | 1.976 | $354.22 | 0.7% |

## Orders queued for next open

none
