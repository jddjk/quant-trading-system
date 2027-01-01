# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `584ceae036a97307`

**NAV: $nan (+nan%)** | Cash $nan

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.3% | -15.1% | 7.4% | -2.10 | -2.50 | -4.8% | -3.12 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.3%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| PFE | nan | $26.55 | nan% |
| GD | nan | $382.86 | nan% |
| SHY | nan | $81.15 | nan% |
| BLK | nan | $1,121.94 | nan% |
| MS | nan | $164.37 | nan% |
| LQD | nan | $102.67 | nan% |
| SO | nan | $93.27 | nan% |
| TLT | nan | $79.17 | nan% |
| IEF | nan | $90.54 | nan% |
| DE | nan | $627.68 | nan% |
| GS | nan | $803.22 | nan% |
| VRTX | nan | $513.85 | nan% |
| LULU | nan | $97.86 | nan% |
| LMT | nan | $634.31 | nan% |
| ASTS | nan | $25.19 | nan% |
| PANW | nan | $522.92 | nan% |
| DDOG | nan | $202.44 | nan% |
| ADBE | nan | $201.79 | nan% |
| ZS | nan | $304.39 | nan% |
| REGN | nan | $1,038.25 | nan% |
| QBTS | nan | $8.81 | nan% |
| MELI | nan | $1,465.02 | nan% |
| NKE | nan | $32.47 | nan% |
| ON | nan | $66.52 | nan% |

## Orders queued for next open

none
