# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `584ceae036a97307`

**NAV: $97,687.56 (-2.31%)** | Cash $14,089.99

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.3% | -15.5% | 7.6% | -2.09 | -2.52 | -4.8% | -3.20 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.1%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $90.51 | 13.9% |
| TLT | 127.418 | $79.45 | 10.4% |
| SHY | 84.182 | $81.11 | 7.0% |
| LULU | 55.057 | $97.78 | 5.5% |
| SO | 56.746 | $94.09 | 5.5% |
| HON | 22.449 | $236.18 | 5.4% |
| GD | 13.184 | $380.47 | 5.1% |
| PFE | 186.910 | $26.67 | 5.1% |
| VRTX | 9.188 | $522.24 | 4.9% |
| BLK | 4.173 | $1,138.94 | 4.9% |
| MS | 27.951 | $166.79 | 4.8% |
| DE | 7.172 | $636.11 | 4.7% |
| LQD | 33.121 | $102.78 | 3.5% |
| LMT | 4.522 | $627.32 | 2.9% |
| GS | 2.457 | $813.62 | 2.0% |

## Orders queued for next open

GD 6.0%, LULU 5.0%, NKE 5.0%, PANW 5.0%, ZS 5.0%, ASTS 5.0%, LMT 5.0%, PFE 5.0%, MELI 5.0%, VRTX 5.0%, HON 5.0%, DE 5.0%, ON 5.0%, MS 5.0%, ADBE 5.0%, REGN 5.0%, DDOG 5.0%, SO 3.2%, GS 2.0%, QBTS 2.0%, BLK 1.7%, IEF 0.0%, TLT 0.0%, LQD 0.0%, SHY 0.0%
