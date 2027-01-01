# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $95,030.16 (-4.97%)** | Cash $245.32

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -5.0% | -30.0% | 22.3% | -1.48 | -1.54 | -8.4% | -3.56 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| ZS | 17.516 | $304.39 | 5.6% |
| LULU | 52.888 | $97.86 | 5.4% |
| LMT | 8.127 | $634.31 | 5.4% |
| GD | 13.319 | $382.86 | 5.4% |
| TMO | 7.018 | $724.79 | 5.4% |
| SO | 54.121 | $93.27 | 5.3% |
| REGN | 4.839 | $1,038.25 | 5.3% |
| QBTS | 567.933 | $8.81 | 5.3% |
| NKE | 153.435 | $32.47 | 5.2% |
| ISRG | 11.568 | $429.76 | 5.2% |
| VRTX | 9.652 | $513.85 | 5.2% |
| MS | 30.040 | $164.37 | 5.2% |
| ADBE | 24.451 | $201.79 | 5.2% |
| MELI | 3.335 | $1,465.02 | 5.1% |
| ON | 72.904 | $66.52 | 5.1% |
| PFE | 177.288 | $26.55 | 5.0% |
| ASTS | 177.429 | $25.19 | 4.7% |
| DE | 5.346 | $627.68 | 3.5% |
| GS | 3.274 | $803.22 | 2.8% |
| MDLZ | 32.394 | $63.17 | 2.2% |
| DDOG | 8.629 | $202.44 | 1.8% |
| RGTI | 36.971 | $10.47 | 0.4% |

## Orders queued for next open

SHY 50.0%, REGN 3.0%, NKE 2.5%, MS 2.5%, LULU 2.5%, ADBE 2.5%, MELI 2.5%, ON 2.5%, ZS 2.5%, QBTS 2.5%, ASTS 2.5%, GD 2.5%, RGTI 2.5%, ISRG 2.5%, VRTX 2.5%, SO 2.5%, LMT 2.5%, PFE 2.5%, DE 1.8%, CRM 1.7%, GS 1.4%, DDOG 1.4%, TMO 0.5%, BKNG 0.3%
