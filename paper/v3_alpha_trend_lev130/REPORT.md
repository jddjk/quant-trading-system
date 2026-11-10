# Paper account: `v3_alpha_trend_lev130`

v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `c42cad6e152aca10`

**NAV: $102,729.37 (+2.73%)** | Cash $-30,033.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.9, VIX/VIX3M 0.96, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.97, shift (Mahalanobis^2) 11.5
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SNOW | 26.850 | $291.14 | 7.6% |
| QBTS | 680.928 | $11.47 | 7.6% |
| PANW | 23.269 | $330.89 | 7.5% |
| ZS | 38.599 | $199.04 | 7.5% |
| UNP | 25.736 | $297.01 | 7.4% |
| COP | 55.296 | $134.47 | 7.2% |
| LULU | 65.873 | $112.53 | 7.2% |
| ADBE | 29.871 | $237.32 | 6.9% |
| ON | 101.515 | $69.11 | 6.8% |
| TMO | 9.296 | $721.63 | 6.5% |
| LMT | 11.353 | $588.19 | 6.5% |
| META | 10.300 | $641.37 | 6.4% |
| JNJ | 23.381 | $282.11 | 6.4% |
| CL | 66.838 | $97.94 | 6.4% |
| DDOG | 36.417 | $179.62 | 6.4% |
| MRK | 43.809 | $148.76 | 6.3% |
| REGN | 7.047 | $919.96 | 6.3% |
| MU | 8.067 | $733.15 | 5.8% |
| NEE | 67.426 | $86.86 | 5.7% |
| ETN | 1.976 | $359.30 | 0.7% |

## Orders queued for next open

none
