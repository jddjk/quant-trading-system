# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $96,437.37 (-3.56%)** | Cash $-75.20

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.6% | -26.3% | 26.5% | -0.98 | -1.36 | -11.3% | -2.33 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 537.453 | $81.05 | 45.2% |
| CURE | 80.505 | $147.00 | 12.3% |
| ASTS | 222.133 | $32.83 | 7.6% |
| QBTS | 500.539 | $10.49 | 5.4% |
| PANW | 10.575 | $493.26 | 5.4% |
| ON | 71.369 | $71.07 | 5.3% |
| ZS | 17.619 | $286.19 | 5.2% |
| MELI | 3.083 | $1,488.75 | 4.8% |
| LULU | 49.114 | $89.94 | 4.6% |
| VRTX | 8.084 | $524.14 | 4.4% |

## Orders queued for next open

none
