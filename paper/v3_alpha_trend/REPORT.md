# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $104,539.40 (+4.54%)** | Cash $996.84

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.5% | 47.1% | 19.3% | 2.14 | 3.89 | -6.7% | 6.98 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 629.390 | $81.11 | 48.8% |
| RGTI | 242.837 | $13.21 | 3.1% |
| SO | 31.965 | $91.78 | 2.8% |
| PANW | 5.992 | $487.45 | 2.8% |
| ON | 40.288 | $71.80 | 2.8% |
| DDOG | 14.214 | $203.12 | 2.8% |
| QBTS | 272.149 | $10.42 | 2.7% |
| REGN | 2.567 | $1,029.90 | 2.5% |
| BKNG | 17.143 | $153.22 | 2.5% |
| TJX | 18.757 | $140.01 | 2.5% |
| MS | 15.533 | $168.21 | 2.5% |
| MELI | 1.777 | $1,456.64 | 2.5% |
| LULU | 28.303 | $90.66 | 2.5% |
| VRTX | 4.867 | $524.96 | 2.4% |
| GD | 6.863 | $367.42 | 2.4% |
| CAT | 4.409 | $571.11 | 2.4% |
| HON | 11.040 | $227.50 | 2.4% |
| ZS | 8.769 | $284.45 | 2.4% |
| NKE | 75.089 | $31.75 | 2.3% |
| PFE | 87.589 | $25.79 | 2.2% |
| ADBE | 6.462 | $205.09 | 1.3% |
| ISRG | 1.396 | $417.49 | 0.6% |

## Orders queued for next open

SHY 50.0%, LMT 3.1%, GD 3.0%, QBTS 2.9%, LULU 2.8%, SO 2.5%, NKE 2.5%, REGN 2.5%, VRTX 2.5%, MELI 2.5%, PANW 2.5%, ZS 2.5%, BKNG 2.5%, RGTI 2.5%, MS 2.5%, ON 2.5%, HON 2.5%, TJX 2.5%, PFE 2.2%, CAT 1.5%, DDOG 1.5%, ISRG 0.6%
