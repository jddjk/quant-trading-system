# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $93,704.87 (-6.30%)** | Cash $-75.20

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.3% | -44.3% | 26.5% | -2.02 | -2.83 | -11.3% | -3.93 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 537.453 | $81.36 | 46.7% |
| CURE | 80.505 | $144.58 | 12.4% |
| ASTS | 222.133 | $25.96 | 6.2% |
| ON | 71.369 | $70.80 | 5.4% |
| PANW | 10.575 | $465.99 | 5.3% |
| ZS | 17.619 | $268.91 | 5.1% |
| QBTS | 500.539 | $9.32 | 5.0% |
| LULU | 49.114 | $92.37 | 4.8% |
| MELI | 3.083 | $1,445.32 | 4.8% |
| VRTX | 8.084 | $528.35 | 4.6% |

## Orders queued for next open

none
