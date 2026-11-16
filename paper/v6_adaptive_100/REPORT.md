# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 5 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $98,004.53 (-2.00%)** | Cash $27.66

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.0% | -71.9% | 14.9% | -6.83 | -5.45 | -2.3% | -31.38 |
| SPY | 0.2% | 15.1% | 13.3% | 3.82 | 15.94 | -0.7% | 21.06 |
| QQQ | 0.1% | 5.1% | 24.9% | 1.64 | 4.20 | -1.5% | 3.38 |
| 60/40 | -0.6% | -33.0% | 9.9% | -0.84 | -8.37 | -0.8% | -40.00 |
| EW universe | -0.0% | -2.5% | 17.0% | 1.93 | 12.17 | -1.3% | -1.89 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 55.617 | $105.65 | 6.0% |
| REGN | 5.463 | $955.47 | 5.3% |
| FTNT | 40.818 | $127.22 | 5.3% |
| LLY | 3.550 | $1,443.50 | 5.2% |
| UNH | 12.540 | $407.46 | 5.2% |
| ETN | 14.384 | $352.97 | 5.2% |
| JNJ | 17.731 | $285.75 | 5.2% |
| CL | 50.804 | $99.67 | 5.2% |
| DUK | 39.201 | $129.16 | 5.2% |
| AMGN | 10.737 | $465.67 | 5.1% |
| GILD | 29.387 | $168.08 | 5.0% |
| MELI | 3.307 | $1,491.49 | 5.0% |
| VRTX | 9.142 | $538.60 | 5.0% |
| TMO | 6.930 | $700.22 | 5.0% |
| NKE | 126.907 | $37.99 | 4.9% |
| ISRG | 10.859 | $443.59 | 4.9% |
| IONQ | 145.269 | $30.86 | 4.6% |
| QBTS | 452.093 | $9.84 | 4.5% |
| RGTI | 397.468 | $10.33 | 4.2% |
| BLK | 3.157 | $1,222.91 | 3.9% |

## Orders queued for next open

none
