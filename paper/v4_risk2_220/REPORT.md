# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $91,588.20 (-8.41%)** | Cash $-75.20

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -8.4% | -56.0% | 25.8% | -3.04 | -4.13 | -11.3% | -4.96 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.3%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 537.453 | $81.50 | 47.8% |
| CURE | 80.505 | $141.04 | 12.4% |
| ASTS | 222.133 | $23.02 | 5.6% |
| PANW | 10.575 | $455.27 | 5.3% |
| ZS | 17.619 | $262.15 | 5.0% |
| ON | 71.369 | $64.65 | 5.0% |
| LULU | 49.114 | $90.50 | 4.9% |
| MELI | 3.083 | $1,418.38 | 4.8% |
| QBTS | 500.539 | $8.69 | 4.7% |
| VRTX | 8.084 | $516.94 | 4.6% |

## Orders queued for next open

none
