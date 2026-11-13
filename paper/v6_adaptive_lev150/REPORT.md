# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 3 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $101,653.31 (+1.65%)** | Cash $-20.77

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 689.4% | 18.2% | 17.18 | nan | 0.0% | nan |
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
| TQQQ | 446.668 | $60.44 | 26.6% |
| LULU | 41.713 | $107.45 | 4.4% |
| REGN | 4.097 | $959.41 | 3.9% |
| FTNT | 30.613 | $128.10 | 3.9% |
| ETN | 10.788 | $360.62 | 3.8% |
| LLY | 2.663 | $1,437.29 | 3.8% |
| UNH | 9.405 | $402.94 | 3.7% |
| DUK | 29.401 | $128.77 | 3.7% |
| AMGN | 8.053 | $468.11 | 3.7% |
| MELI | 2.481 | $1,512.02 | 3.7% |
| VRTX | 6.856 | $547.03 | 3.7% |
| GILD | 22.040 | $169.73 | 3.7% |
| CL | 38.103 | $98.00 | 3.7% |
| TMO | 5.198 | $717.71 | 3.7% |
| JNJ | 13.298 | $280.41 | 3.7% |
| IONQ | 108.951 | $34.06 | 3.7% |
| ISRG | 8.144 | $449.53 | 3.6% |
| NKE | 95.180 | $38.32 | 3.6% |
| QBTS | 339.070 | $10.65 | 3.6% |
| RGTI | 298.101 | $11.11 | 3.3% |
| BLK | 2.368 | $1,226.31 | 2.9% |

## Orders queued for next open

none
