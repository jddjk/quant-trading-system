# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 35 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $94,594.37 (-5.41%)** | Cash $369.56

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -5.4% | -33.8% | 13.1% | -3.08 | -3.47 | -7.7% | -4.41 |
| SPY | -1.9% | -13.0% | 24.9% | -0.44 | -0.67 | -9.4% | -1.39 |
| QQQ | -0.5% | -3.7% | 36.4% | 0.06 | 0.10 | -11.9% | -0.31 |
| 60/40 | -1.4% | -9.9% | 13.6% | -0.69 | -1.11 | -5.3% | -1.88 |
| EW universe | 0.0% | 0.2% | 26.7% | 0.12 | 0.20 | -10.7% | 0.02 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 115.903 | $81.11 | 9.9% |
| LULU | 55.788 | $97.78 | 5.8% |
| CRM | 32.824 | $156.29 | 5.4% |
| MELI | 3.185 | $1,493.68 | 5.0% |
| NOW | 58.082 | $80.25 | 4.9% |
| INTU | 16.259 | $277.85 | 4.8% |
| FTNT | 21.518 | $208.01 | 4.7% |
| ZS | 14.927 | $293.71 | 4.6% |
| SBUX | 40.343 | $107.82 | 4.6% |
| HON | 18.394 | $236.18 | 4.6% |
| NKE | 129.346 | $33.42 | 4.6% |
| JPM | 13.706 | $311.19 | 4.5% |
| BAC | 90.272 | $47.19 | 4.5% |
| ON | 62.893 | $67.55 | 4.5% |
| DDOG | 21.761 | $195.04 | 4.5% |
| ADBE | 20.594 | $205.01 | 4.5% |
| IONQ | 131.070 | $32.05 | 4.4% |
| UBER | 69.305 | $58.86 | 4.3% |
| QBTS | 453.197 | $8.99 | 4.3% |
| RGTI | 376.521 | $10.56 | 4.2% |
| ISRG | 1.980 | $432.49 | 0.9% |

## Orders queued for next open

none
