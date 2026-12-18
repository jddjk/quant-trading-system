# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $103,529.70 (+3.53%)** | Cash $996.84

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.5% | 36.6% | 19.5% | 1.64 | 2.99 | -6.7% | 5.43 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 629.390 | $81.36 | 49.5% |
| SO | 31.965 | $91.70 | 2.8% |
| DDOG | 14.214 | $201.23 | 2.8% |
| ON | 40.288 | $70.80 | 2.8% |
| PANW | 5.992 | $465.99 | 2.7% |
| RGTI | 242.837 | $11.25 | 2.6% |
| REGN | 2.567 | $1,023.72 | 2.5% |
| LULU | 28.303 | $92.37 | 2.5% |
| MS | 15.533 | $167.80 | 2.5% |
| TJX | 18.757 | $138.80 | 2.5% |
| VRTX | 4.867 | $528.35 | 2.5% |
| MELI | 1.777 | $1,445.32 | 2.5% |
| NKE | 75.089 | $34.01 | 2.5% |
| BKNG | 17.143 | $148.21 | 2.5% |
| QBTS | 272.149 | $9.32 | 2.4% |
| CAT | 4.409 | $569.64 | 2.4% |
| GD | 6.863 | $359.28 | 2.4% |
| HON | 11.040 | $221.11 | 2.4% |
| ZS | 8.769 | $268.91 | 2.3% |
| PFE | 87.589 | $26.01 | 2.2% |
| ADBE | 6.462 | $202.45 | 1.3% |
| ISRG | 1.396 | $410.22 | 0.6% |

## Orders queued for next open

none
