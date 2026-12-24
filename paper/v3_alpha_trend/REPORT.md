# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $104,076.97 (+4.08%)** | Cash $82.94

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.1% | 38.4% | 18.8% | 1.77 | 3.21 | -6.7% | 5.69 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 646.192 | $81.07 | 50.3% |
| LMT | 5.295 | $614.74 | 3.1% |
| GD | 8.483 | $378.31 | 3.1% |
| SO | 31.965 | $92.81 | 2.9% |
| PANW | 5.992 | $492.88 | 2.8% |
| ON | 40.288 | $68.06 | 2.6% |
| MELI | 1.777 | $1,508.90 | 2.6% |
| REGN | 2.567 | $1,032.19 | 2.5% |
| BKNG | 17.143 | $152.83 | 2.5% |
| MS | 15.533 | $167.29 | 2.5% |
| LULU | 28.303 | $91.71 | 2.5% |
| TJX | 18.757 | $137.51 | 2.5% |
| QBTS | 272.149 | $9.38 | 2.5% |
| HON | 11.040 | $229.11 | 2.4% |
| VRTX | 4.867 | $517.44 | 2.4% |
| ZS | 8.769 | $282.74 | 2.4% |
| NKE | 75.089 | $32.62 | 2.4% |
| PFE | 87.589 | $26.27 | 2.2% |
| RGTI | 195.303 | $11.39 | 2.1% |
| CAT | 2.781 | $574.32 | 1.5% |
| DDOG | 7.650 | $196.45 | 1.4% |
| ISRG | 1.396 | $431.72 | 0.6% |

## Orders queued for next open

none
