# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 33 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $94,942.68 (-5.06%)** | Cash $369.56

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -5.1% | -33.5% | 13.4% | -3.01 | -3.35 | -7.7% | -4.38 |
| SPY | -1.3% | -10.0% | 25.7% | -0.30 | -0.46 | -9.4% | -1.07 |
| QQQ | 0.4% | 3.1% | 37.5% | 0.24 | 0.40 | -11.9% | 0.27 |
| 60/40 | -1.0% | -7.5% | 14.0% | -0.50 | -0.81 | -5.3% | -1.42 |
| EW universe | 0.3% | 2.8% | 28.0% | 0.20 | 0.36 | -10.8% | 0.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 115.903 | $81.13 | 9.9% |
| LULU | 55.788 | $96.18 | 5.7% |
| CRM | 32.824 | $156.67 | 5.4% |
| MELI | 3.185 | $1,529.80 | 5.1% |
| NOW | 58.082 | $80.26 | 4.9% |
| INTU | 16.259 | $284.41 | 4.9% |
| FTNT | 21.518 | $202.14 | 4.6% |
| ON | 62.893 | $68.99 | 4.6% |
| ZS | 14.927 | $289.42 | 4.6% |
| HON | 18.394 | $234.48 | 4.5% |
| ADBE | 20.594 | $209.30 | 4.5% |
| NKE | 129.346 | $33.29 | 4.5% |
| SBUX | 40.343 | $106.66 | 4.5% |
| BAC | 90.272 | $47.45 | 4.5% |
| DDOG | 21.761 | $196.83 | 4.5% |
| UBER | 69.305 | $61.67 | 4.5% |
| JPM | 13.706 | $311.50 | 4.5% |
| QBTS | 453.197 | $9.18 | 4.4% |
| IONQ | 131.070 | $31.02 | 4.3% |
| RGTI | 376.521 | $10.78 | 4.3% |
| ISRG | 1.980 | $438.28 | 0.9% |

## Orders queued for next open

none
