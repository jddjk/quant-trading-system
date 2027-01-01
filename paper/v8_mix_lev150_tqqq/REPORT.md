# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 10 | **Fingerprint:** `b919b44384678917`

**NAV: $101,206.75 (+1.21%)** | Cash $1,314.28

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.2% | 39.9% | 7.0% | 5.14 | 11.53 | -0.9% | 46.22 |
| SPY | 5.1% | 307.8% | 20.1% | 6.95 | 27.47 | -1.4% | 214.54 |
| QQQ | 5.0% | 290.6% | 27.5% | 5.04 | 20.82 | -1.6% | 176.48 |
| 60/40 | 2.7% | 110.2% | 11.2% | 6.51 | 24.54 | -1.0% | 114.14 |
| EW universe | 4.8% | 275.2% | 20.6% | 6.42 | 23.53 | -1.0% | 272.83 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 527.203 | $81.15 | 42.3% |
| TQQQ | 243.543 | $51.82 | 12.5% |
| FTNT | 11.514 | $214.82 | 2.4% |
| LULU | 24.446 | $97.86 | 2.4% |
| CSCO | 17.356 | $137.38 | 2.4% |
| SNOW | 7.714 | $306.89 | 2.3% |
| PLTR | 11.005 | $212.92 | 2.3% |
| SBUX | 21.586 | $107.37 | 2.3% |
| AVGO | 5.872 | $393.69 | 2.3% |
| AMGN | 4.821 | $472.89 | 2.3% |
| TMO | 3.142 | $724.79 | 2.3% |
| V | 5.134 | $443.11 | 2.2% |
| MA | 3.362 | $676.52 | 2.2% |
| GE | 6.465 | $351.43 | 2.2% |
| REGN | 2.187 | $1,038.25 | 2.2% |
| ETN | 6.856 | $331.14 | 2.2% |
| NKE | 69.210 | $32.47 | 2.2% |
| GS | 2.775 | $803.22 | 2.2% |
| MELI | 1.505 | $1,465.02 | 2.2% |
| META | 3.078 | $705.19 | 2.1% |
| INTU | 7.603 | $275.70 | 2.1% |
| RKLB | 19.325 | $53.46 | 1.0% |

## Orders queued for next open

SHY 42.5%, TQQQ 12.5%, AMGN 2.3%, TMO 2.3%, V 2.3%, SBUX 2.3%, MA 2.3%, REGN 2.3%, NKE 2.3%, GE 2.3%, MELI 2.3%, GS 2.3%, LULU 2.3%, CSCO 2.3%, SNOW 2.3%, ETN 2.3%, AVGO 2.3%, META 2.3%, FTNT 2.3%, PLTR 2.2%, INTU 2.1%, RKLB 1.1%, SHOP 0.5%, DDOG 0.5%, QCOM 0.4%
