# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $96,357.87 (-3.64%)** | Cash $-172.76

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.6% | -24.0% | 25.3% | -0.95 | -1.30 | -11.3% | -2.13 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.8% | 0.98 | 1.72 | -10.9% | 2.64 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 423.212 | $81.12 | 35.6% |
| DRN | 1226.608 | $11.01 | 14.0% |
| CURE | 67.404 | $154.61 | 10.8% |
| LULU | 57.971 | $99.08 | 6.0% |
| ZS | 17.619 | $289.85 | 5.3% |
| ON | 71.369 | $69.19 | 5.1% |
| NKE | 145.771 | $33.69 | 5.1% |
| MELI | 3.083 | $1,515.59 | 4.8% |
| QBTS | 500.539 | $8.72 | 4.5% |
| ASTS | 159.480 | $26.50 | 4.4% |
| VRTX | 8.084 | $522.51 | 4.4% |
| PANW | 0.173 | $500.11 | 0.1% |

## Orders queued for next open

none
