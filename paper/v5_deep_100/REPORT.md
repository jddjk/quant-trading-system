# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $98,609.94 (-1.39%)** | Cash $-817.54

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.4% | -11.8% | 35.9% | -0.18 | -0.27 | -8.7% | -1.36 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 93.3%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 606.234 | $81.36 | 50.0% |
| KO | 30.250 | $92.79 | 2.8% |
| CL | 29.564 | $94.25 | 2.8% |
| SO | 30.114 | $91.70 | 2.8% |
| ON | 38.806 | $70.80 | 2.8% |
| DUK | 21.754 | $125.28 | 2.8% |
| ZS | 9.734 | $268.91 | 2.7% |
| COP | 20.229 | $127.07 | 2.6% |
| TMO | 3.580 | $712.05 | 2.6% |
| MS | 15.166 | $167.80 | 2.6% |
| NEE | 30.635 | $81.33 | 2.5% |
| T | 108.469 | $22.76 | 2.5% |
| VRTX | 4.663 | $528.35 | 2.5% |
| AMGN | 5.192 | $471.95 | 2.5% |
| PG | 14.123 | $171.90 | 2.5% |
| AXP | 8.113 | $298.12 | 2.5% |
| ADBE | 11.795 | $202.45 | 2.4% |
| UNP | 8.238 | $278.78 | 2.3% |
| MDLZ | 35.924 | $62.62 | 2.3% |
| HON | 9.687 | $221.11 | 2.2% |
| PFE | 52.825 | $26.01 | 1.4% |
| GILD | 5.330 | $154.56 | 0.8% |

## Orders queued for next open

none
