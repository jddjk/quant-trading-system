# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `4158baa4526040b0`

**NAV: $101,326.03 (+1.33%)** | Cash $71.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.3% | 11.3% | 22.3% | 0.59 | 1.08 | -8.2% | 1.37 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 309.327 | $81.07 | 24.7% |
| ASTS | 232.198 | $30.12 | 6.9% |
| LULU | 61.484 | $91.71 | 5.6% |
| ON | 80.091 | $68.06 | 5.4% |
| ZS | 19.108 | $282.74 | 5.3% |
| JPM | 16.719 | $307.50 | 5.1% |
| MS | 30.309 | $167.29 | 5.0% |
| HON | 21.990 | $229.11 | 5.0% |
| NEE | 59.923 | $83.04 | 4.9% |
| SO | 52.731 | $92.81 | 4.8% |
| NKE | 148.664 | $32.62 | 4.8% |
| VRTX | 9.333 | $517.44 | 4.8% |
| UNP | 16.494 | $284.78 | 4.6% |
| CURE | 28.513 | $148.01 | 4.2% |
| TMO | 4.568 | $718.05 | 3.2% |
| COP | 23.064 | $135.24 | 3.1% |
| QBTS | 198.525 | $9.38 | 1.8% |
| PFE | 22.697 | $26.27 | 0.6% |
| AMGN | 0.253 | $466.96 | 0.1% |

## Orders queued for next open

SHY 22.0%, LULU 5.6%, NKE 5.0%, JPM 5.0%, ON 5.0%, ASTS 5.0%, MS 5.0%, ZS 5.0%, QBTS 5.0%, HON 5.0%, AXP 5.0%, NEE 5.0%, SO 4.8%, UNP 4.6%, DRN 4.5%, CURE 3.5%, ADBE 1.9%, MELI 1.4%, SBUX 1.2%, UBER 0.4%
