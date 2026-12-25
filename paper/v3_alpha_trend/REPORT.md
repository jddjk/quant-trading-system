# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $104,283.01 (+4.28%)** | Cash $82.94

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.3% | 39.1% | 18.5% | 1.82 | 3.24 | -6.7% | 5.80 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.2%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 646.192 | $81.08 | 50.2% |
| LMT | 5.295 | $620.56 | 3.2% |
| GD | 8.483 | $379.17 | 3.1% |
| SO | 31.965 | $93.43 | 2.9% |
| PANW | 5.992 | $496.60 | 2.9% |
| ON | 40.288 | $69.32 | 2.7% |
| LULU | 28.303 | $95.47 | 2.6% |
| MELI | 1.777 | $1,517.36 | 2.6% |
| REGN | 2.567 | $1,043.34 | 2.6% |
| TJX | 18.757 | $138.94 | 2.5% |
| MS | 15.533 | $167.72 | 2.5% |
| BKNG | 17.143 | $151.22 | 2.5% |
| HON | 11.040 | $231.82 | 2.5% |
| VRTX | 4.867 | $522.31 | 2.4% |
| ZS | 8.769 | $287.24 | 2.4% |
| NKE | 75.089 | $33.01 | 2.4% |
| QBTS | 272.149 | $8.97 | 2.3% |
| PFE | 87.589 | $26.45 | 2.2% |
| RGTI | 195.303 | $10.66 | 2.0% |
| CAT | 2.781 | $586.40 | 1.6% |
| DDOG | 7.650 | $195.20 | 1.4% |
| ISRG | 1.396 | $436.00 | 0.6% |

## Orders queued for next open

GD 5.0%, LULU 5.0%, VRTX 5.0%, LMT 5.0%, MS 5.0%, MELI 5.0%, PANW 5.0%, NKE 5.0%, REGN 5.0%, ZS 5.0%, QBTS 5.0%, ON 5.0%, AMD 5.0%, RGTI 5.0%, DE 5.0%, PFE 5.0%, SO 5.0%, BKNG 5.0%, HON 4.9%, TJX 4.4%, ADBE 0.7%
