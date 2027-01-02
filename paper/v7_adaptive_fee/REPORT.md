# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 37 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $98,666.09 (-1.33%)** | Cash $285.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.3% | -9.0% | 19.5% | -0.32 | -0.36 | -6.4% | -1.41 |
| SPY | -3.6% | -22.5% | 24.4% | -0.85 | -1.32 | -9.4% | -2.40 |
| QQQ | -2.3% | -15.1% | 35.5% | -0.25 | -0.41 | -11.9% | -1.27 |
| 60/40 | -2.8% | -18.1% | 13.4% | -1.27 | -2.10 | -5.3% | -3.45 |
| EW universe | -1.6% | -10.5% | 26.6% | -0.24 | -0.39 | -10.8% | -0.98 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 123.696 | $80.92 | 10.1% |
| NKE | 165.952 | $32.44 | 5.5% |
| ISRG | 12.395 | $430.44 | 5.4% |
| ON | 80.487 | $65.46 | 5.3% |
| MELI | 3.430 | $1,478.85 | 5.1% |
| CRM | 32.737 | $152.53 | 5.1% |
| ASTS | 194.085 | $24.83 | 4.9% |
| ZS | 15.930 | $301.12 | 4.9% |
| LULU | 46.092 | $98.66 | 4.6% |
| JPM | 14.628 | $305.29 | 4.5% |
| ADBE | 21.978 | $202.20 | 4.5% |
| QCOM | 27.958 | $158.28 | 4.5% |
| HON | 19.441 | $227.27 | 4.5% |
| SBUX | 41.772 | $105.71 | 4.5% |
| BAC | 94.193 | $46.49 | 4.4% |
| DE | 6.988 | $615.51 | 4.4% |
| TJX | 30.751 | $138.42 | 4.3% |
| QBTS | 483.667 | $8.45 | 4.1% |
| RGTI | 367.409 | $9.90 | 3.7% |
| DDOG | 15.526 | $200.73 | 3.2% |
| REGN | 2.150 | $1,026.73 | 2.2% |

## Orders queued for next open

SHY 10.0%, ZS 6.7%, ON 5.6%, ASTS 5.5%, ISRG 5.4%, MELI 5.1%, LULU 4.5%, NKE 4.5%, QCOM 4.5%, ADBE 4.5%, CRM 4.5%, QBTS 4.5%, JPM 4.5%, RGTI 4.5%, HON 4.5%, BAC 4.5%, DE 4.4%, TJX 4.3%, DDOG 4.3%, RKLB 3.0%, MCHP 0.6%
