# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 28 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $93,176.12 (-6.82%)** | Cash $666.09

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.8% | -48.3% | 13.7% | -4.70 | -5.33 | -7.7% | -6.31 |
| SPY | -4.5% | -34.7% | 27.2% | -1.39 | -2.22 | -9.4% | -3.70 |
| QQQ | -1.8% | -15.3% | 40.2% | -0.22 | -0.38 | -11.9% | -1.29 |
| 60/40 | -2.8% | -23.5% | 14.7% | -1.67 | -2.79 | -5.3% | -4.46 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.53 | -0.98 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 622.744 | $81.36 | 54.4% |
| DDOG | 10.893 | $201.23 | 2.4% |
| BAC | 47.012 | $46.11 | 2.3% |
| JPM | 7.160 | $300.90 | 2.3% |
| ADBE | 10.584 | $202.45 | 2.3% |
| UBER | 36.290 | $58.93 | 2.3% |
| T | 93.686 | $22.76 | 2.3% |
| HON | 9.583 | $221.11 | 2.3% |
| QBTS | 226.944 | $9.32 | 2.3% |
| NKE | 62.135 | $34.01 | 2.3% |
| IBM | 7.803 | $270.82 | 2.3% |
| INTU | 7.706 | $274.02 | 2.3% |
| FTNT | 11.743 | $179.48 | 2.3% |
| DUK | 16.746 | $125.28 | 2.3% |
| PG | 12.196 | $171.90 | 2.3% |
| SBUX | 20.352 | $102.78 | 2.2% |
| ZS | 7.664 | $268.91 | 2.2% |
| SO | 22.339 | $91.70 | 2.2% |
| AXP | 6.831 | $298.12 | 2.2% |
| NEE | 24.892 | $81.33 | 2.2% |
| MA | 2.756 | $645.77 | 1.9% |

## Orders queued for next open

none
