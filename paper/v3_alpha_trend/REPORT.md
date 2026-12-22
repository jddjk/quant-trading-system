# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $104,673.75 (+4.67%)** | Cash $82.94

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.7% | 46.8% | 19.0% | 2.07 | 3.67 | -6.7% | 6.94 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.0%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 646.192 | $81.05 | 50.0% |
| LMT | 5.295 | $609.81 | 3.1% |
| GD | 8.483 | $374.88 | 3.0% |
| PANW | 5.992 | $493.26 | 2.8% |
| SO | 31.965 | $92.14 | 2.8% |
| ON | 40.288 | $71.07 | 2.7% |
| QBTS | 272.149 | $10.49 | 2.7% |
| MELI | 1.777 | $1,488.75 | 2.5% |
| REGN | 2.567 | $1,029.86 | 2.5% |
| MS | 15.533 | $168.40 | 2.5% |
| BKNG | 17.143 | $151.25 | 2.5% |
| TJX | 18.757 | $136.33 | 2.4% |
| VRTX | 4.867 | $524.14 | 2.4% |
| LULU | 28.303 | $89.94 | 2.4% |
| HON | 11.040 | $229.60 | 2.4% |
| ZS | 8.769 | $286.19 | 2.4% |
| RGTI | 195.303 | $12.78 | 2.4% |
| NKE | 75.089 | $32.39 | 2.3% |
| PFE | 87.589 | $26.11 | 2.2% |
| CAT | 2.781 | $581.44 | 1.5% |
| DDOG | 7.650 | $204.14 | 1.5% |
| ISRG | 1.396 | $429.90 | 0.6% |

## Orders queued for next open

none
