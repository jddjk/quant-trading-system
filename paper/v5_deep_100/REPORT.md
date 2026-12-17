# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $97,797.48 (-2.20%)** | Cash $-817.35

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.2% | -18.8% | 36.5% | -0.44 | -0.68 | -8.7% | -2.15 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 93.4%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 606.234 | $81.50 | 50.5% |
| KO | 30.250 | $93.14 | 2.9% |
| CL | 29.564 | $94.25 | 2.8% |
| SO | 30.114 | $90.74 | 2.8% |
| DUK | 21.754 | $123.92 | 2.8% |
| ZS | 9.734 | $262.15 | 2.6% |
| ON | 38.806 | $64.65 | 2.6% |
| TMO | 3.580 | $698.45 | 2.6% |
| COP | 20.229 | $123.54 | 2.6% |
| NEE | 30.635 | $80.09 | 2.5% |
| MS | 15.166 | $161.36 | 2.5% |
| PG | 14.123 | $172.78 | 2.5% |
| T | 108.469 | $22.43 | 2.5% |
| AMGN | 5.192 | $466.91 | 2.5% |
| VRTX | 4.663 | $516.94 | 2.5% |
| ADBE | 11.795 | $201.28 | 2.4% |
| AXP | 8.113 | $289.07 | 2.4% |
| UNP | 8.238 | $275.75 | 2.3% |
| MDLZ | 35.924 | $62.59 | 2.3% |
| HON | 9.687 | $215.94 | 2.1% |
| PFE | 52.825 | $25.50 | 1.4% |
| GILD | 5.330 | $155.24 | 0.8% |

## Orders queued for next open

none
