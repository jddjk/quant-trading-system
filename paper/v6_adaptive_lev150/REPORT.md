# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 5 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $99,262.19 (-0.74%)** | Cash $15.73

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.7% | -37.3% | 21.9% | -0.58 | -1.84 | -2.4% | -15.85 |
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
| TQQQ | 446.668 | $57.68 | 26.0% |
| LULU | 41.713 | $105.65 | 4.4% |
| REGN | 4.097 | $955.47 | 3.9% |
| FTNT | 30.613 | $127.22 | 3.9% |
| LLY | 2.663 | $1,443.50 | 3.9% |
| UNH | 9.405 | $407.46 | 3.9% |
| ETN | 10.788 | $352.97 | 3.8% |
| JNJ | 13.298 | $285.75 | 3.8% |
| CL | 38.103 | $99.67 | 3.8% |
| DUK | 29.401 | $129.16 | 3.8% |
| AMGN | 8.053 | $465.67 | 3.8% |
| GILD | 22.040 | $168.08 | 3.7% |
| MELI | 2.481 | $1,491.49 | 3.7% |
| VRTX | 6.856 | $538.60 | 3.7% |
| TMO | 5.198 | $700.22 | 3.7% |
| NKE | 95.180 | $37.99 | 3.6% |
| ISRG | 8.144 | $443.59 | 3.6% |
| IONQ | 108.951 | $30.86 | 3.4% |
| QBTS | 339.070 | $9.84 | 3.4% |
| RGTI | 298.101 | $10.33 | 3.1% |
| BLK | 2.368 | $1,222.91 | 2.9% |

## Orders queued for next open

none
