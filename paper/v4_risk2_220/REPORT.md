# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $95,737.41 (-4.26%)** | Cash $-172.76

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.3% | -29.0% | 25.9% | -1.16 | -1.64 | -11.3% | -2.57 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 423.212 | $81.08 | 35.8% |
| DRN | 1226.608 | $10.63 | 13.6% |
| CURE | 67.404 | $150.95 | 10.6% |
| LULU | 57.971 | $95.47 | 5.8% |
| ZS | 17.619 | $287.24 | 5.3% |
| ON | 71.369 | $69.32 | 5.2% |
| NKE | 145.771 | $33.01 | 5.0% |
| MELI | 3.083 | $1,517.36 | 4.9% |
| ASTS | 159.480 | $28.56 | 4.8% |
| QBTS | 500.539 | $8.97 | 4.7% |
| VRTX | 8.084 | $522.31 | 4.4% |
| PANW | 0.173 | $496.60 | 0.1% |

## Orders queued for next open

none
