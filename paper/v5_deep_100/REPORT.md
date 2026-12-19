# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $99,090.24 (-0.91%)** | Cash $-817.73

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.9% | -7.6% | 35.3% | 0.02 | 0.04 | -8.7% | -0.87 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 93.3%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 606.234 | $81.11 | 49.6% |
| KO | 30.250 | $93.38 | 2.9% |
| CL | 29.564 | $95.20 | 2.8% |
| ON | 38.806 | $71.80 | 2.8% |
| ZS | 9.734 | $284.45 | 2.8% |
| SO | 30.114 | $91.78 | 2.8% |
| DUK | 21.754 | $125.48 | 2.8% |
| COP | 20.229 | $129.81 | 2.7% |
| T | 108.469 | $23.62 | 2.6% |
| MS | 15.166 | $168.21 | 2.6% |
| TMO | 3.580 | $712.39 | 2.6% |
| NEE | 30.635 | $82.24 | 2.5% |
| AMGN | 5.192 | $475.54 | 2.5% |
| PG | 14.123 | $174.28 | 2.5% |
| AXP | 8.113 | $302.22 | 2.5% |
| VRTX | 4.663 | $524.96 | 2.5% |
| ADBE | 11.795 | $205.09 | 2.4% |
| UNP | 8.238 | $281.92 | 2.3% |
| MDLZ | 35.924 | $63.11 | 2.3% |
| HON | 9.687 | $227.50 | 2.2% |
| PFE | 52.825 | $25.79 | 1.4% |
| GILD | 5.330 | $156.56 | 0.8% |

## Orders queued for next open

SHY 50.0%, LULU 2.8%, NKE 2.5%, SO 2.5%, DUK 2.5%, CL 2.5%, ON 2.5%, MS 2.5%, ZS 2.5%, PG 2.5%, HON 2.5%, MDLZ 2.5%, TMO 2.5%, ISRG 2.5%, ADBE 2.5%, KO 2.5%, ETN 2.5%, AXP 2.5%, NEE 2.5%, T 1.8%, QBTS 1.5%, PFE 1.3%, COP 0.1%
