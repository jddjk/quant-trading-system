# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 37 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $95,345.52 (-4.65%)** | Cash $275.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.7% | -28.4% | 20.8% | -1.43 | -1.91 | -10.5% | -2.71 |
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
| SHY | 119.534 | $80.92 | 10.1% |
| NKE | 160.367 | $32.44 | 5.5% |
| ISRG | 11.985 | $430.44 | 5.4% |
| ON | 77.778 | $65.46 | 5.3% |
| MELI | 3.315 | $1,478.85 | 5.1% |
| CRM | 31.635 | $152.53 | 5.1% |
| ASTS | 187.556 | $24.83 | 4.9% |
| ZS | 15.394 | $301.12 | 4.9% |
| LULU | 44.541 | $98.66 | 4.6% |
| JPM | 14.135 | $305.29 | 4.5% |
| ADBE | 21.239 | $202.20 | 4.5% |
| QCOM | 27.018 | $158.28 | 4.5% |
| HON | 18.785 | $227.27 | 4.5% |
| SBUX | 40.362 | $105.71 | 4.5% |
| BAC | 90.939 | $46.49 | 4.4% |
| DE | 6.752 | $615.51 | 4.4% |
| TJX | 29.709 | $138.42 | 4.3% |
| QBTS | 467.395 | $8.45 | 4.1% |
| RGTI | 355.190 | $9.90 | 3.7% |
| DDOG | 15.007 | $200.73 | 3.2% |
| REGN | 2.078 | $1,026.73 | 2.2% |

## Orders queued for next open

SHY 10.0%, ZS 6.7%, ON 5.6%, ASTS 5.5%, ISRG 5.4%, MELI 5.1%, LULU 4.5%, NKE 4.5%, QCOM 4.5%, ADBE 4.5%, CRM 4.5%, QBTS 4.5%, JPM 4.5%, RGTI 4.5%, HON 4.5%, BAC 4.5%, DE 4.4%, TJX 4.3%, DDOG 4.3%, RKLB 3.0%, MCHP 0.6%
