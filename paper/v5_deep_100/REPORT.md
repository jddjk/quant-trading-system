# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $99,052.73 (-0.95%)** | Cash $-1,121.73

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.9% | -7.7% | 34.7% | -0.05 | -0.07 | -8.7% | -0.88 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.8%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 606.234 | $81.05 | 49.6% |
| KO | 30.250 | $92.78 | 2.8% |
| CL | 29.564 | $94.53 | 2.8% |
| ZS | 9.734 | $286.19 | 2.8% |
| SO | 30.114 | $92.14 | 2.8% |
| LULU | 30.744 | $89.94 | 2.8% |
| ON | 38.806 | $71.07 | 2.8% |
| DUK | 21.754 | $125.64 | 2.8% |
| TMO | 3.580 | $721.57 | 2.6% |
| MS | 15.166 | $168.40 | 2.6% |
| ISRG | 5.916 | $429.90 | 2.6% |
| NKE | 78.176 | $32.39 | 2.6% |
| NEE | 30.635 | $82.23 | 2.5% |
| ETN | 7.316 | $337.04 | 2.5% |
| PG | 14.123 | $173.06 | 2.5% |
| AXP | 8.113 | $299.53 | 2.5% |
| ADBE | 11.795 | $202.61 | 2.4% |
| MDLZ | 35.924 | $62.71 | 2.3% |
| HON | 9.687 | $229.60 | 2.2% |
| T | 75.229 | $23.57 | 1.8% |
| QBTS | 135.272 | $10.49 | 1.4% |
| PFE | 52.825 | $26.11 | 1.4% |
| COP | 0.841 | $132.37 | 0.1% |

## Orders queued for next open

none
