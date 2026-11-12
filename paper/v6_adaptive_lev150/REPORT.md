# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 2 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $100,014.94 (+0.01%)** | Cash $-20.76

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
| TQQQ | 446.668 | $56.56 | 25.3% |
| LULU | 41.713 | $110.37 | 4.6% |
| ETN | 10.788 | $354.22 | 3.8% |
| LLY | 2.663 | $1,432.29 | 3.8% |
| IONQ | 108.951 | $34.99 | 3.8% |
| UNH | 9.405 | $405.12 | 3.8% |
| DUK | 29.401 | $128.94 | 3.8% |
| FTNT | 30.613 | $123.57 | 3.8% |
| GILD | 22.040 | $170.87 | 3.8% |
| VRTX | 6.856 | $547.89 | 3.8% |
| REGN | 4.097 | $916.06 | 3.8% |
| AMGN | 8.053 | $465.23 | 3.7% |
| CL | 38.103 | $98.09 | 3.7% |
| JNJ | 13.298 | $280.78 | 3.7% |
| TMO | 5.198 | $718.20 | 3.7% |
| MELI | 2.481 | $1,490.24 | 3.7% |
| NKE | 95.180 | $38.67 | 3.7% |
| ISRG | 8.144 | $450.04 | 3.7% |
| RGTI | 298.101 | $12.15 | 3.6% |
| QBTS | 339.070 | $10.48 | 3.6% |
| BLK | 2.368 | $1,222.15 | 2.9% |

## Orders queued for next open

none
