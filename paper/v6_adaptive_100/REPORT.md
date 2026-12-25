# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 32 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $93,981.21 (-6.02%)** | Cash $369.56

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.0% | -39.6% | 13.2% | -3.74 | -4.11 | -7.7% | -5.17 |
| SPY | -2.1% | -15.9% | 26.0% | -0.53 | -0.81 | -9.4% | -1.69 |
| QQQ | -0.1% | -1.1% | 38.1% | 0.15 | 0.25 | -11.9% | -0.09 |
| 60/40 | -1.4% | -11.1% | 14.1% | -0.73 | -1.19 | -5.3% | -2.11 |
| EW universe | -0.2% | -1.9% | 28.4% | 0.06 | 0.12 | -10.8% | -0.18 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 115.903 | $81.08 | 10.0% |
| LULU | 55.788 | $95.47 | 5.7% |
| CRM | 32.824 | $153.80 | 5.4% |
| MELI | 3.185 | $1,517.36 | 5.1% |
| INTU | 16.259 | $279.00 | 4.8% |
| NOW | 58.082 | $78.08 | 4.8% |
| ON | 62.893 | $69.32 | 4.6% |
| FTNT | 21.518 | $199.41 | 4.6% |
| ZS | 14.927 | $287.24 | 4.6% |
| NKE | 129.346 | $33.01 | 4.5% |
| HON | 18.394 | $231.82 | 4.5% |
| SBUX | 40.343 | $105.40 | 4.5% |
| DDOG | 21.761 | $195.20 | 4.5% |
| UBER | 69.305 | $61.22 | 4.5% |
| JPM | 13.706 | $308.99 | 4.5% |
| BAC | 90.272 | $46.89 | 4.5% |
| ADBE | 20.594 | $205.06 | 4.5% |
| IONQ | 131.070 | $31.21 | 4.4% |
| QBTS | 453.197 | $8.97 | 4.3% |
| RGTI | 376.521 | $10.66 | 4.3% |
| ISRG | 1.980 | $436.00 | 0.9% |

## Orders queued for next open

none
