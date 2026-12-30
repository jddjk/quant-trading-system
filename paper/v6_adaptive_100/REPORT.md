# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 34 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $94,290.25 (-5.71%)** | Cash $369.56

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -5.7% | -36.2% | 13.3% | -3.33 | -3.79 | -7.7% | -4.72 |
| SPY | -1.6% | -11.3% | 25.3% | -0.36 | -0.54 | -9.4% | -1.20 |
| QQQ | 0.1% | 0.6% | 36.9% | 0.18 | 0.29 | -11.9% | 0.05 |
| 60/40 | -1.1% | -8.2% | 13.8% | -0.56 | -0.89 | -5.3% | -1.56 |
| EW universe | 0.2% | 1.4% | 27.6% | 0.16 | 0.28 | -10.8% | 0.13 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 115.903 | $81.12 | 10.0% |
| LULU | 55.788 | $99.08 | 5.9% |
| CRM | 32.824 | $156.03 | 5.4% |
| MELI | 3.185 | $1,515.59 | 5.1% |
| NOW | 58.082 | $79.62 | 4.9% |
| INTU | 16.259 | $279.92 | 4.8% |
| FTNT | 21.518 | $202.79 | 4.6% |
| NKE | 129.346 | $33.69 | 4.6% |
| SBUX | 40.343 | $107.89 | 4.6% |
| ON | 62.893 | $69.19 | 4.6% |
| ZS | 14.927 | $289.85 | 4.6% |
| HON | 18.394 | $234.90 | 4.6% |
| JPM | 13.706 | $311.42 | 4.5% |
| ADBE | 20.594 | $207.25 | 4.5% |
| BAC | 90.272 | $47.23 | 4.5% |
| DDOG | 21.761 | $194.53 | 4.5% |
| UBER | 69.305 | $60.86 | 4.5% |
| QBTS | 453.197 | $8.72 | 4.2% |
| IONQ | 131.070 | $29.57 | 4.1% |
| RGTI | 376.521 | $10.23 | 4.1% |
| ISRG | 1.980 | $436.40 | 0.9% |

## Orders queued for next open

none
