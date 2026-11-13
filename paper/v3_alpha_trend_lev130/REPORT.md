# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $103,764.33 (+3.76%)** | Cash $-30,045.09

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.8% | 2128.6% | 29.7% | 12.85 | nan | -0.9% | 2498.58 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SNOW | 26.850 | $301.22 | 7.8% |
| PANW | 23.269 | $334.47 | 7.5% |
| UNP | 25.736 | $302.11 | 7.5% |
| COP | 55.296 | $137.86 | 7.3% |
| ZS | 38.599 | $193.79 | 7.2% |
| ON | 101.515 | $73.62 | 7.2% |
| QBTS | 680.928 | $10.65 | 7.0% |
| ADBE | 29.871 | $237.60 | 6.8% |
| LULU | 65.873 | $107.45 | 6.8% |
| LMT | 11.353 | $610.05 | 6.7% |
| REGN | 7.047 | $959.41 | 6.5% |
| DDOG | 36.417 | $184.38 | 6.5% |
| TMO | 9.296 | $717.71 | 6.4% |
| JNJ | 23.381 | $280.41 | 6.3% |
| CL | 66.838 | $98.00 | 6.3% |
| MU | 8.067 | $811.30 | 6.3% |
| META | 10.300 | $628.77 | 6.2% |
| MRK | 43.809 | $147.18 | 6.2% |
| NEE | 67.426 | $85.99 | 5.6% |
| ETN | 1.976 | $360.62 | 0.7% |

## Orders queued for next open

none
