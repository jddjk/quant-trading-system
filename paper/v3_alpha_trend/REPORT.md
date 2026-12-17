# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $102,096.56 (+2.10%)** | Cash $996.84

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.1% | 21.4% | 19.5% | 0.98 | 1.78 | -6.7% | 3.17 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.5%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 629.390 | $81.50 | 50.2% |
| SO | 31.965 | $90.74 | 2.8% |
| PANW | 5.992 | $455.27 | 2.7% |
| DDOG | 14.214 | $186.30 | 2.6% |
| REGN | 2.567 | $1,022.52 | 2.6% |
| TJX | 18.757 | $139.82 | 2.6% |
| ON | 40.288 | $64.65 | 2.6% |
| LULU | 28.303 | $90.50 | 2.5% |
| RGTI | 242.837 | $10.42 | 2.5% |
| NKE | 75.089 | $33.59 | 2.5% |
| MELI | 1.777 | $1,418.38 | 2.5% |
| VRTX | 4.867 | $516.94 | 2.5% |
| MS | 15.533 | $161.36 | 2.5% |
| BKNG | 17.143 | $146.09 | 2.5% |
| GD | 6.863 | $358.98 | 2.4% |
| CAT | 4.409 | $544.63 | 2.4% |
| HON | 11.040 | $215.94 | 2.3% |
| QBTS | 272.149 | $8.69 | 2.3% |
| ZS | 8.769 | $262.15 | 2.3% |
| PFE | 87.589 | $25.50 | 2.2% |
| ADBE | 6.462 | $201.28 | 1.3% |
| ISRG | 1.396 | $407.17 | 0.6% |

## Orders queued for next open

none
