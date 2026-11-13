# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 3 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $99,548.96 (-0.45%)** | Cash $-21.01

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.5% | -43.4% | 2.2% | -10.08 | nan | -0.5% | -96.28 |
| SPY | 0.9% | 227.5% | 18.9% | 10.62 | nan | -0.4% | 618.15 |
| QQQ | 1.6% | 660.9% | 33.6% | 8.33 | nan | -0.7% | 978.17 |
| 60/40 | 0.2% | 27.5% | 14.9% | 6.01 | nan | -0.6% | 48.62 |
| EW universe | 1.3% | 389.9% | 20.4% | 12.10 | nan | -0.3% | 1430.84 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 55.617 | $107.45 | 6.0% |
| REGN | 5.463 | $959.41 | 5.3% |
| FTNT | 40.818 | $128.10 | 5.3% |
| ETN | 14.384 | $360.62 | 5.2% |
| LLY | 3.550 | $1,437.29 | 5.1% |
| UNH | 12.540 | $402.94 | 5.1% |
| DUK | 39.201 | $128.77 | 5.1% |
| AMGN | 10.737 | $468.11 | 5.0% |
| MELI | 3.307 | $1,512.02 | 5.0% |
| VRTX | 9.142 | $547.03 | 5.0% |
| GILD | 29.387 | $169.73 | 5.0% |
| CL | 50.804 | $98.00 | 5.0% |
| TMO | 6.930 | $717.71 | 5.0% |
| JNJ | 17.731 | $280.41 | 5.0% |
| IONQ | 145.269 | $34.06 | 5.0% |
| ISRG | 10.859 | $449.53 | 4.9% |
| NKE | 126.907 | $38.32 | 4.9% |
| QBTS | 452.093 | $10.65 | 4.8% |
| RGTI | 397.468 | $11.11 | 4.4% |
| BLK | 3.157 | $1,226.31 | 3.9% |

## Orders queued for next open

none
