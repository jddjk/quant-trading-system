# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 2 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $99,675.23 (-0.32%)** | Cash $-21.01

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 55.617 | $110.37 | 6.2% |
| ETN | 14.384 | $354.22 | 5.1% |
| LLY | 3.550 | $1,432.29 | 5.1% |
| IONQ | 145.269 | $34.99 | 5.1% |
| UNH | 12.540 | $405.12 | 5.1% |
| DUK | 39.201 | $128.94 | 5.1% |
| FTNT | 40.818 | $123.57 | 5.1% |
| GILD | 29.387 | $170.87 | 5.0% |
| VRTX | 9.142 | $547.89 | 5.0% |
| REGN | 5.463 | $916.06 | 5.0% |
| AMGN | 10.737 | $465.23 | 5.0% |
| CL | 50.804 | $98.09 | 5.0% |
| JNJ | 17.731 | $280.78 | 5.0% |
| TMO | 6.930 | $718.20 | 5.0% |
| MELI | 3.307 | $1,490.24 | 4.9% |
| NKE | 126.907 | $38.67 | 4.9% |
| ISRG | 10.859 | $450.04 | 4.9% |
| RGTI | 397.468 | $12.15 | 4.8% |
| QBTS | 452.093 | $10.48 | 4.8% |
| BLK | 3.157 | $1,222.15 | 3.9% |

## Orders queued for next open

none
