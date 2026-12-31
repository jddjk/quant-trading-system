# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $100,992.95 (+0.99%)** | Cash $245.32

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.0% | 7.4% | 16.1% | 0.51 | 0.76 | -7.3% | 1.00 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| LULU | 52.888 | $97.78 | 5.1% |
| ZS | 17.516 | $293.71 | 5.1% |
| NKE | 153.435 | $33.42 | 5.1% |
| HON | 21.710 | $236.18 | 5.1% |
| TMO | 7.018 | $729.65 | 5.1% |
| QBTS | 567.933 | $8.99 | 5.1% |
| LMT | 8.127 | $627.32 | 5.0% |
| SO | 54.121 | $94.09 | 5.0% |
| REGN | 4.839 | $1,048.05 | 5.0% |
| GD | 13.319 | $380.47 | 5.0% |
| VRTX | 9.652 | $522.24 | 5.0% |
| ADBE | 24.451 | $205.01 | 5.0% |
| MS | 30.040 | $166.79 | 5.0% |
| ISRG | 11.568 | $432.49 | 5.0% |
| MELI | 3.335 | $1,493.68 | 4.9% |
| ON | 72.904 | $67.55 | 4.9% |
| PFE | 177.288 | $26.67 | 4.7% |
| ASTS | 177.429 | $26.47 | 4.7% |
| DE | 5.346 | $636.11 | 3.4% |
| GS | 3.274 | $813.62 | 2.6% |
| MDLZ | 32.394 | $64.40 | 2.1% |
| DDOG | 8.629 | $195.04 | 1.7% |
| RGTI | 36.971 | $10.56 | 0.4% |

## Orders queued for next open

none
