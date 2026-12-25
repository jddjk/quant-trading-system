# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $101,059.19 (+1.06%)** | Cash $440.23

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.1% | 8.7% | 16.7% | 0.58 | 0.87 | -7.3% | 1.18 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 89.6%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 621.808 | $81.08 | 49.9% |
| LMT | 4.898 | $620.56 | 3.0% |
| SO | 30.828 | $93.43 | 2.9% |
| ON | 39.384 | $69.32 | 2.7% |
| ISRG | 6.029 | $436.00 | 2.6% |
| TMO | 3.630 | $719.78 | 2.6% |
| MELI | 1.721 | $1,517.36 | 2.6% |
| REGN | 2.501 | $1,043.34 | 2.6% |
| GD | 6.746 | $379.17 | 2.5% |
| LULU | 26.606 | $95.47 | 2.5% |
| HON | 10.956 | $231.82 | 2.5% |
| MS | 15.134 | $167.72 | 2.5% |
| VRTX | 4.728 | $522.31 | 2.4% |
| ZS | 8.543 | $287.24 | 2.4% |
| NKE | 73.159 | $33.01 | 2.4% |
| PFE | 88.109 | $26.45 | 2.3% |
| ADBE | 10.164 | $205.06 | 2.1% |
| QBTS | 232.062 | $8.97 | 2.1% |
| DE | 2.822 | $638.08 | 1.8% |
| GS | 1.631 | $815.61 | 1.3% |
| DDOG | 5.668 | $195.20 | 1.1% |
| MDLZ | 16.076 | $63.27 | 1.0% |
| AMGN | 2.051 | $473.88 | 1.0% |
| COP | 3.409 | $135.37 | 0.5% |
| RGTI | 36.971 | $10.66 | 0.4% |

## Orders queued for next open

LULU 5.0%, MS 5.0%, HON 5.0%, NKE 5.0%, MELI 5.0%, ON 5.0%, ZS 5.0%, GD 5.0%, QBTS 5.0%, SO 5.0%, REGN 5.0%, ADBE 5.0%, LMT 5.0%, ISRG 5.0%, ASTS 5.0%, VRTX 5.0%, TMO 5.0%, PFE 4.6%, DE 3.4%, GS 2.6%, MDLZ 2.0%, DDOG 1.7%, RGTI 0.6%
