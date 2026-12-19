# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $100,891.37 (+0.89%)** | Cash $507.18

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.9% | 8.0% | 17.5% | 0.67 | 1.03 | -7.3% | 1.09 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 614.038 | $81.11 | 49.4% |
| SO | 30.828 | $91.78 | 2.8% |
| ON | 39.384 | $71.80 | 2.8% |
| DDOG | 13.848 | $203.12 | 2.8% |
| TMO | 3.630 | $712.39 | 2.6% |
| REGN | 2.501 | $1,029.90 | 2.6% |
| BKNG | 16.702 | $153.22 | 2.5% |
| RGTI | 193.368 | $13.21 | 2.5% |
| MS | 15.134 | $168.21 | 2.5% |
| HON | 10.956 | $227.50 | 2.5% |
| VRTX | 4.728 | $524.96 | 2.5% |
| GD | 6.746 | $367.42 | 2.5% |
| AMGN | 5.137 | $475.54 | 2.4% |
| ZS | 8.543 | $284.45 | 2.4% |
| LULU | 26.606 | $90.66 | 2.4% |
| UNP | 8.260 | $281.92 | 2.3% |
| NKE | 73.159 | $31.75 | 2.3% |
| PFE | 88.109 | $25.79 | 2.3% |
| ADBE | 10.164 | $205.09 | 2.1% |
| DE | 2.822 | $622.73 | 1.7% |
| COP | 11.410 | $129.81 | 1.5% |
| MDLZ | 16.076 | $63.11 | 1.0% |
| ISRG | 2.045 | $417.49 | 0.8% |
| BLK | 0.394 | $1,106.31 | 0.4% |

## Orders queued for next open

SHY 50.0%, LMT 2.9%, LULU 2.8%, SO 2.5%, ON 2.5%, ZS 2.5%, QBTS 2.5%, MS 2.5%, REGN 2.5%, NKE 2.5%, HON 2.5%, MELI 2.5%, GD 2.5%, TMO 2.5%, ISRG 2.5%, VRTX 2.5%, PFE 2.2%, ADBE 2.1%, DE 1.7%, GS 1.3%, MDLZ 1.3%, DDOG 1.2%, AMGN 1.0%, RGTI 0.5%, COP 0.4%
