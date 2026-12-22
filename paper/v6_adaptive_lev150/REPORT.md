# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 30 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $91,861.21 (-8.14%)** | Cash $650.10

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -8.1% | -52.2% | 18.4% | -3.82 | -4.07 | -11.2% | -4.65 |
| SPY | -2.5% | -19.8% | 26.8% | -0.66 | -1.04 | -9.4% | -2.11 |
| QQQ | -0.0% | -0.2% | 39.1% | 0.18 | 0.31 | -11.9% | -0.02 |
| 60/40 | -1.7% | -13.8% | 14.5% | -0.89 | -1.46 | -5.3% | -2.62 |
| EW universe | 0.0% | 0.2% | 29.3% | 0.15 | 0.27 | -10.8% | 0.02 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.5%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 608.608 | $81.05 | 53.7% |
| QBTS | 221.793 | $10.49 | 2.5% |
| FTNT | 11.477 | $195.13 | 2.4% |
| DDOG | 10.646 | $204.14 | 2.4% |
| T | 91.559 | $23.57 | 2.3% |
| BAC | 45.945 | $46.90 | 2.3% |
| HON | 9.365 | $229.60 | 2.3% |
| IBM | 7.626 | $281.44 | 2.3% |
| ZS | 7.490 | $286.19 | 2.3% |
| UBER | 35.467 | $60.42 | 2.3% |
| JPM | 6.998 | $305.93 | 2.3% |
| ADBE | 10.344 | $202.61 | 2.3% |
| INTU | 7.531 | $276.47 | 2.3% |
| PG | 11.919 | $173.06 | 2.2% |
| SBUX | 19.890 | $103.44 | 2.2% |
| DUK | 16.366 | $125.64 | 2.2% |
| SO | 21.831 | $92.14 | 2.2% |
| NEE | 24.326 | $82.23 | 2.2% |
| AXP | 6.676 | $299.53 | 2.2% |
| NKE | 60.724 | $32.39 | 2.1% |
| MA | 2.694 | $658.99 | 1.9% |

## Orders queued for next open

none
