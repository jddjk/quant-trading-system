# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $99,409.84 (-0.59%)** | Cash $-1,122.25

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.6% | -4.6% | 33.6% | 0.03 | 0.04 | -8.7% | -0.52 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 606.234 | $81.08 | 49.4% |
| LULU | 30.744 | $95.47 | 3.0% |
| CL | 29.564 | $95.81 | 2.8% |
| KO | 30.250 | $93.59 | 2.8% |
| SO | 30.114 | $93.43 | 2.8% |
| ZS | 9.734 | $287.24 | 2.8% |
| DUK | 21.754 | $127.59 | 2.8% |
| ON | 38.806 | $69.32 | 2.7% |
| NKE | 78.176 | $33.01 | 2.6% |
| ISRG | 5.916 | $436.00 | 2.6% |
| TMO | 3.580 | $719.78 | 2.6% |
| NEE | 30.635 | $83.53 | 2.6% |
| MS | 15.166 | $167.72 | 2.6% |
| PG | 14.123 | $175.13 | 2.5% |
| ETN | 7.316 | $335.89 | 2.5% |
| AXP | 8.113 | $302.54 | 2.5% |
| ADBE | 11.795 | $205.06 | 2.4% |
| MDLZ | 35.924 | $63.27 | 2.3% |
| HON | 9.687 | $231.82 | 2.3% |
| T | 75.229 | $24.18 | 1.8% |
| PFE | 52.825 | $26.45 | 1.4% |
| QBTS | 135.272 | $8.97 | 1.2% |
| COP | 0.841 | $135.37 | 0.1% |

## Orders queued for next open

NKE 5.0%, LULU 5.0%, ON 5.0%, ADBE 5.0%, DUK 5.0%, QBTS 5.0%, MS 5.0%, CL 5.0%, ZS 5.0%, SO 5.0%, PG 5.0%, ISRG 5.0%, HON 5.0%, INTU 5.0%, RKLB 5.0%, ETN 4.8%, AXP 4.8%, TMO 4.7%, MDLZ 4.4%, ASTS 2.7%, PFE 2.7%, CRM 0.5%, KO 0.4%
