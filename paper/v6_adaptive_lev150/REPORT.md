# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 27 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $90,243.61 (-9.76%)** | Cash $650.10

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -9.8% | -63.0% | 18.6% | -5.24 | -5.64 | -11.2% | -5.62 |
| SPY | -7.5% | -53.1% | 25.4% | -2.82 | -4.20 | -9.4% | -5.66 |
| QQQ | -5.9% | -44.8% | 38.4% | -1.38 | -2.28 | -11.9% | -3.78 |
| 60/40 | -4.4% | -35.4% | 13.9% | -3.06 | -4.80 | -5.3% | -6.73 |
| EW universe | -5.3% | -40.8% | 28.4% | -1.72 | -3.02 | -10.8% | -3.79 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.5%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 608.608 | $81.50 | 55.0% |
| ADBE | 10.344 | $201.28 | 2.3% |
| UBER | 35.467 | $58.30 | 2.3% |
| PG | 11.919 | $172.78 | 2.3% |
| BAC | 45.945 | $44.78 | 2.3% |
| T | 91.559 | $22.43 | 2.3% |
| JPM | 6.998 | $292.01 | 2.3% |
| IBM | 7.626 | $267.77 | 2.3% |
| NKE | 60.724 | $33.59 | 2.3% |
| INTU | 7.531 | $269.89 | 2.3% |
| DUK | 16.366 | $123.92 | 2.2% |
| HON | 9.365 | $215.94 | 2.2% |
| SBUX | 19.890 | $100.61 | 2.2% |
| FTNT | 11.477 | $174.13 | 2.2% |
| DDOG | 10.646 | $186.30 | 2.2% |
| SO | 21.831 | $90.74 | 2.2% |
| ZS | 7.490 | $262.15 | 2.2% |
| NEE | 24.326 | $80.09 | 2.2% |
| AXP | 6.676 | $289.07 | 2.1% |
| QBTS | 221.793 | $8.69 | 2.1% |
| MA | 2.694 | $642.64 | 1.9% |

## Orders queued for next open

none
