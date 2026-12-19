# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $95,146.42 (-4.85%)** | Cash $-75.20

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.9% | -35.1% | 26.6% | -1.35 | -1.90 | -11.3% | -3.11 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 537.453 | $81.11 | 45.8% |
| CURE | 80.505 | $145.20 | 12.3% |
| ASTS | 222.133 | $28.12 | 6.6% |
| QBTS | 500.539 | $10.42 | 5.5% |
| PANW | 10.575 | $487.45 | 5.4% |
| ON | 71.369 | $71.80 | 5.4% |
| ZS | 17.619 | $284.45 | 5.3% |
| MELI | 3.083 | $1,456.64 | 4.7% |
| LULU | 49.114 | $90.66 | 4.7% |
| VRTX | 8.084 | $524.96 | 4.5% |

## Orders queued for next open

none
