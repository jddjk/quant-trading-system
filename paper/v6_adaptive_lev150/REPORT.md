# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 29 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $91,732.90 (-8.27%)** | Cash $650.10

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -8.3% | -54.0% | 18.6% | -3.81 | -4.15 | -11.2% | -4.81 |
| SPY | -3.4% | -26.5% | 27.0% | -0.88 | -1.40 | -9.4% | -2.83 |
| QQQ | -0.2% | -1.9% | 39.8% | 0.20 | 0.34 | -11.9% | -0.16 |
| 60/40 | -2.3% | -18.6% | 14.6% | -1.09 | -1.83 | -5.3% | -3.53 |
| EW universe | -0.4% | -3.7% | 29.8% | 0.10 | 0.18 | -10.8% | -0.35 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 608.608 | $81.11 | 53.8% |
| QBTS | 221.793 | $10.42 | 2.5% |
| FTNT | 11.477 | $189.82 | 2.4% |
| T | 91.559 | $23.62 | 2.4% |
| DDOG | 10.646 | $203.12 | 2.4% |
| BAC | 45.945 | $46.56 | 2.3% |
| HON | 9.365 | $227.50 | 2.3% |
| ZS | 7.490 | $284.45 | 2.3% |
| JPM | 6.998 | $304.23 | 2.3% |
| UBER | 35.467 | $59.83 | 2.3% |
| ADBE | 10.344 | $205.09 | 2.3% |
| IBM | 7.626 | $276.58 | 2.3% |
| INTU | 7.531 | $277.76 | 2.3% |
| SBUX | 19.890 | $104.88 | 2.3% |
| PG | 11.919 | $174.28 | 2.3% |
| DUK | 16.366 | $125.48 | 2.2% |
| AXP | 6.676 | $302.22 | 2.2% |
| SO | 21.831 | $91.78 | 2.2% |
| NEE | 24.326 | $82.24 | 2.2% |
| NKE | 60.724 | $31.75 | 2.1% |
| MA | 2.694 | $654.80 | 1.9% |

## Orders queued for next open

none
