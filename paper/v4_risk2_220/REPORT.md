# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $96,647.84 (-3.35%)** | Cash $-172.76

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.4% | -22.9% | 25.7% | -0.88 | -1.23 | -11.3% | -2.03 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 423.212 | $81.13 | 35.5% |
| DRN | 1226.608 | $11.01 | 14.0% |
| CURE | 67.404 | $154.97 | 10.8% |
| LULU | 57.971 | $96.18 | 5.8% |
| ZS | 17.619 | $289.42 | 5.3% |
| ON | 71.369 | $68.99 | 5.1% |
| NKE | 145.771 | $33.29 | 5.0% |
| MELI | 3.083 | $1,529.80 | 4.9% |
| QBTS | 500.539 | $9.18 | 4.8% |
| ASTS | 159.480 | $27.83 | 4.6% |
| VRTX | 8.084 | $525.41 | 4.4% |
| PANW | 0.173 | $500.95 | 0.1% |

## Orders queued for next open

none
