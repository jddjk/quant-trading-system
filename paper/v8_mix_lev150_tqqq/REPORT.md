# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 8 | **Fingerprint:** `b919b44384678917`

**NAV: $101,959.59 (+1.96%)** | Cash $1,314.28

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.0% | 101.1% | 6.1% | 12.49 | 89.00 | -0.1% | 800.91 |
| SPY | 6.4% | 846.0% | 19.6% | 11.35 | 106.63 | -0.4% | 2226.09 |
| QQQ | 6.4% | 834.1% | 29.1% | 7.78 | 20.43 | -1.3% | 642.65 |
| 60/40 | 3.5% | 250.3% | 10.6% | 11.53 | 104.60 | -0.2% | 1155.88 |
| EW universe | 5.8% | 651.5% | 21.4% | 9.40 | 26.06 | -0.8% | 777.20 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 527.203 | $81.12 | 41.9% |
| TQQQ | 243.543 | $54.01 | 12.9% |
| LULU | 24.446 | $99.08 | 2.4% |
| AVGO | 5.872 | $404.12 | 2.3% |
| FTNT | 11.514 | $202.79 | 2.3% |
| SNOW | 7.714 | $302.31 | 2.3% |
| NKE | 69.210 | $33.69 | 2.3% |
| SBUX | 21.586 | $107.89 | 2.3% |
| GE | 6.465 | $359.23 | 2.3% |
| ETN | 6.856 | $336.07 | 2.3% |
| V | 5.134 | $447.08 | 2.3% |
| CSCO | 17.356 | $132.20 | 2.3% |
| MA | 3.362 | $682.01 | 2.2% |
| AMGN | 4.821 | $474.83 | 2.2% |
| TMO | 3.142 | $727.25 | 2.2% |
| MELI | 1.505 | $1,515.59 | 2.2% |
| PLTR | 11.005 | $206.82 | 2.2% |
| REGN | 2.187 | $1,040.00 | 2.2% |
| GS | 2.775 | $817.37 | 2.2% |
| META | 3.078 | $729.11 | 2.2% |
| INTU | 7.603 | $279.92 | 2.1% |
| RKLB | 19.325 | $54.21 | 1.0% |

## Orders queued for next open

none
