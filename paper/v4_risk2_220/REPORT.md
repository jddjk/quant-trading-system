# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $95,187.12 (-4.81%)** | Cash $-75.20

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.8% | -33.0% | 26.2% | -1.35 | -1.94 | -11.3% | -2.93 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 537.453 | $81.07 | 45.8% |
| CURE | 80.505 | $148.01 | 12.5% |
| ASTS | 222.133 | $30.12 | 7.0% |
| PANW | 10.575 | $492.88 | 5.5% |
| ZS | 17.619 | $282.74 | 5.2% |
| ON | 71.369 | $68.06 | 5.1% |
| QBTS | 500.539 | $9.38 | 4.9% |
| MELI | 3.083 | $1,508.90 | 4.9% |
| LULU | 49.114 | $91.71 | 4.7% |
| VRTX | 8.084 | $517.44 | 4.4% |

## Orders queued for next open

SHY 36.0%, DRN 13.4%, CURE 10.6%, LULU 5.6%, ASTS 5.0%, QBTS 5.0%, ZS 5.0%, ON 5.0%, NKE 5.0%, MELI 4.9%, VRTX 4.4%, PANW 0.1%
