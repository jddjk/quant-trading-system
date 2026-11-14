# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $102,395.17 (+2.40%)** | Cash $-30,058.50

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.4% | 229.7% | 27.7% | 5.75 | 18.37 | -1.3% | 174.06 |
| SPY | 2.6% | 263.7% | 20.0% | 8.35 | 53.88 | -0.7% | 368.31 |
| QQQ | 3.6% | 502.0% | 33.0% | 6.62 | 22.50 | -1.5% | 330.40 |
| 60/40 | 0.8% | 46.8% | 14.0% | 5.28 | 77.37 | -0.8% | 56.87 |
| EW universe | 3.2% | 398.3% | 27.6% | 7.22 | 75.44 | -1.3% | 305.43 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SNOW | 26.850 | $298.70 | 7.8% |
| COP | 55.296 | $142.28 | 7.7% |
| UNP | 25.736 | $302.44 | 7.6% |
| PANW | 23.269 | $322.66 | 7.3% |
| ZS | 38.599 | $193.22 | 7.3% |
| ADBE | 29.871 | $243.08 | 7.1% |
| ON | 101.515 | $71.06 | 7.0% |
| LULU | 65.873 | $105.65 | 6.8% |
| LMT | 11.353 | $596.04 | 6.6% |
| REGN | 7.047 | $955.47 | 6.6% |
| DDOG | 36.417 | $184.46 | 6.6% |
| QBTS | 680.928 | $9.84 | 6.5% |
| JNJ | 23.381 | $285.75 | 6.5% |
| CL | 66.838 | $99.67 | 6.5% |
| TMO | 9.296 | $700.22 | 6.4% |
| MRK | 43.809 | $147.76 | 6.3% |
| META | 10.300 | $623.61 | 6.3% |
| MU | 8.067 | $778.31 | 6.1% |
| NEE | 67.426 | $85.12 | 5.6% |
| ETN | 1.976 | $352.97 | 0.7% |

## Orders queued for next open

MRK 8.0%, LULU 7.4%, ADBE 6.9%, REGN 6.5%, CL 6.5%, FTNT 6.5%, COP 6.5%, LMT 6.5%, ETN 6.5%, MDLZ 6.5%, TMO 6.5%, JNJ 6.5%, UNP 6.5%, HON 6.5%, PFE 6.5%, GE 6.5%, ON 5.7%, NEE 5.6%, BLK 5.4%, MU 4.0%, AMGN 2.1%, IBM 0.4%
