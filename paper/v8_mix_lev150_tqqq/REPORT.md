# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 5 | **Fingerprint:** `b919b44384678917`

**NAV: $100,522.60 (+0.52%)** | Cash $646.69

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.5% | 38.9% | 2.3% | 12.21 | nan | -0.0% | 2772.34 |
| SPY | 5.0% | 2084.5% | 24.9% | 12.47 | nan | -0.4% | 5484.84 |
| QQQ | 4.9% | 1957.5% | 38.9% | 8.06 | nan | -1.3% | 1508.13 |
| 60/40 | 2.7% | 437.9% | 13.4% | 12.62 | nan | -0.2% | 2022.47 |
| EW universe | 4.7% | 1712.9% | 28.1% | 10.54 | nan | -0.8% | 2043.49 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 951.971 | $81.07 | 76.8% |
| FTNT | 6.349 | $196.73 | 1.2% |
| PLTR | 6.019 | $205.75 | 1.2% |
| GE | 3.496 | $347.91 | 1.2% |
| CSCO | 9.267 | $130.62 | 1.2% |
| MELI | 0.792 | $1,508.90 | 1.2% |
| META | 1.626 | $732.04 | 1.2% |
| AVGO | 3.041 | $388.94 | 1.2% |
| V | 2.693 | $438.72 | 1.2% |
| MA | 1.757 | $669.88 | 1.2% |
| SBUX | 11.214 | $104.72 | 1.2% |
| SNOW | 3.928 | $294.59 | 1.2% |
| TMO | 1.591 | $718.05 | 1.1% |
| LULU | 12.431 | $91.71 | 1.1% |
| ETN | 3.449 | $329.44 | 1.1% |
| REGN | 1.095 | $1,032.19 | 1.1% |
| AMGN | 2.419 | $466.96 | 1.1% |
| GS | 1.391 | $811.48 | 1.1% |
| NKE | 33.343 | $32.62 | 1.1% |
| INTU | 3.893 | $278.02 | 1.1% |
| RKLB | 9.788 | $56.24 | 0.5% |

## Orders queued for next open

SHY 42.5%, TQQQ 12.5%, MA 2.3%, V 2.3%, SBUX 2.3%, AMGN 2.3%, REGN 2.3%, TMO 2.3%, NKE 2.3%, MELI 2.3%, GE 2.3%, GS 2.3%, LULU 2.3%, CSCO 2.3%, SNOW 2.3%, AVGO 2.3%, ETN 2.3%, FTNT 2.3%, META 2.3%, PLTR 2.2%, INTU 2.1%, RKLB 1.1%, SHOP 0.5%, DDOG 0.5%, QCOM 0.4%
