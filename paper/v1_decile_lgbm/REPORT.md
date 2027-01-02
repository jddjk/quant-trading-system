# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `584ceae036a97307`

**NAV: $96,117.03 (-3.88%)** | Cash $4,987.33

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.9% | -23.6% | 7.8% | -3.11 | -3.96 | -4.8% | -4.89 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.3%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| GD | 15.509 | $380.81 | 6.1% |
| HON | 22.449 | $227.27 | 5.3% |
| DDOG | 24.605 | $200.73 | 5.1% |
| LULU | 50.041 | $98.66 | 5.1% |
| PFE | 186.910 | $26.41 | 5.1% |
| LMT | 7.800 | $628.87 | 5.1% |
| ZS | 16.119 | $301.12 | 5.0% |
| PANW | 9.435 | $514.17 | 5.0% |
| ADBE | 23.880 | $202.20 | 5.0% |
| MELI | 3.262 | $1,478.85 | 5.0% |
| REGN | 4.671 | $1,026.73 | 5.0% |
| NKE | 146.268 | $32.44 | 4.9% |
| VRTX | 9.188 | $512.51 | 4.9% |
| ON | 71.736 | $65.46 | 4.9% |
| ASTS | 185.936 | $24.83 | 4.8% |
| MS | 27.951 | $163.47 | 4.8% |
| DE | 7.172 | $615.51 | 4.6% |
| SO | 33.614 | $92.63 | 3.2% |
| GS | 2.457 | $797.02 | 2.0% |
| QBTS | 220.917 | $8.45 | 1.9% |
| BLK | 1.414 | $1,104.59 | 1.6% |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, GD 5.6%, PFE 5.0%, LULU 5.0%, AXP 5.0%, HON 5.0%, MS 5.0%, DE 5.0%, REGN 5.0%, LQD 3.5%, SO 3.2%, NKE 2.7%, LMT 1.9%, BLK 1.6%
