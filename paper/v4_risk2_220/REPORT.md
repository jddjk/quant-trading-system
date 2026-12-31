# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $96,045.87 (-3.95%)** | Cash $-91.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.0% | -25.2% | 24.9% | -1.02 | -1.39 | -11.3% | -2.23 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 423.212 | $81.11 | 35.7% |
| DRN | 1226.608 | $10.73 | 13.7% |
| CURE | 67.404 | $155.45 | 10.9% |
| LULU | 57.971 | $97.78 | 5.9% |
| ZS | 17.619 | $293.71 | 5.4% |
| NKE | 145.771 | $33.42 | 5.1% |
| ON | 71.369 | $67.55 | 5.0% |
| MELI | 3.083 | $1,493.68 | 4.8% |
| QBTS | 500.539 | $8.99 | 4.7% |
| VRTX | 8.084 | $522.24 | 4.4% |
| ASTS | 159.480 | $26.47 | 4.4% |
| PANW | 0.173 | $507.71 | 0.1% |

## Orders queued for next open

none
