# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 30 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $93,995.66 (-6.00%)** | Cash $666.09

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.0% | -41.6% | 13.6% | -3.83 | -4.30 | -7.7% | -5.43 |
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
| SHY | 622.744 | $81.05 | 53.7% |
| QBTS | 226.944 | $10.49 | 2.5% |
| FTNT | 11.743 | $195.13 | 2.4% |
| DDOG | 10.893 | $204.14 | 2.4% |
| T | 93.686 | $23.57 | 2.3% |
| BAC | 47.012 | $46.90 | 2.3% |
| HON | 9.583 | $229.60 | 2.3% |
| IBM | 7.803 | $281.44 | 2.3% |
| ZS | 7.664 | $286.19 | 2.3% |
| UBER | 36.290 | $60.42 | 2.3% |
| JPM | 7.160 | $305.93 | 2.3% |
| ADBE | 10.584 | $202.61 | 2.3% |
| INTU | 7.706 | $276.47 | 2.3% |
| PG | 12.196 | $173.06 | 2.2% |
| SBUX | 20.352 | $103.44 | 2.2% |
| DUK | 16.746 | $125.64 | 2.2% |
| SO | 22.339 | $92.14 | 2.2% |
| NEE | 24.892 | $82.23 | 2.2% |
| AXP | 6.831 | $299.53 | 2.2% |
| NKE | 62.135 | $32.39 | 2.1% |
| MA | 2.756 | $658.99 | 1.9% |

## Orders queued for next open

none
