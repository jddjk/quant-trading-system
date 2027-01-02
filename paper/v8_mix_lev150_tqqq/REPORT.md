# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 11 | **Fingerprint:** `b919b44384678917`

**NAV: $100,257.75 (+0.26%)** | Cash $1,314.28

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.3% | 6.7% | 8.5% | 2.11 | 4.06 | -1.8% | 3.74 |
| SPY | 4.3% | 185.8% | 20.3% | 5.68 | 25.15 | -2.3% | 81.75 |
| QQQ | 3.9% | 160.4% | 27.2% | 3.96 | 18.32 | -2.7% | 59.62 |
| 60/40 | 1.8% | 54.9% | 12.2% | 4.43 | 15.16 | -1.9% | 29.32 |
| EW universe | 3.9% | 162.3% | 20.7% | 5.15 | 20.75 | -1.9% | 84.63 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 527.203 | $80.92 | 42.6% |
| TQQQ | 243.543 | $50.05 | 12.2% |
| FTNT | 11.514 | $213.67 | 2.5% |
| SNOW | 7.714 | $312.80 | 2.4% |
| LULU | 24.446 | $98.66 | 2.4% |
| CSCO | 17.356 | $134.31 | 2.3% |
| PLTR | 11.005 | $210.54 | 2.3% |
| SBUX | 21.586 | $105.71 | 2.3% |
| AVGO | 5.872 | $386.85 | 2.3% |
| AMGN | 4.821 | $470.33 | 2.3% |
| TMO | 3.142 | $720.36 | 2.3% |
| REGN | 2.187 | $1,026.73 | 2.2% |
| NKE | 69.210 | $32.44 | 2.2% |
| MA | 3.362 | $663.60 | 2.2% |
| V | 5.134 | $434.24 | 2.2% |
| MELI | 1.505 | $1,478.85 | 2.2% |
| ETN | 6.856 | $324.49 | 2.2% |
| GS | 2.775 | $797.02 | 2.2% |
| GE | 6.465 | $340.96 | 2.2% |
| META | 3.078 | $703.13 | 2.2% |
| INTU | 7.603 | $274.99 | 2.1% |
| RKLB | 19.325 | $51.95 | 1.0% |

## Orders queued for next open

SHY 55.0%, AMGN 2.3%, TMO 2.3%, V 2.3%, REGN 2.3%, SBUX 2.3%, NKE 2.3%, MA 2.3%, GE 2.3%, GS 2.3%, MELI 2.3%, LULU 2.3%, CSCO 2.3%, SNOW 2.3%, ETN 2.3%, AVGO 2.3%, META 2.3%, FTNT 2.3%, PLTR 2.2%, INTU 2.1%, RKLB 1.1%, SHOP 0.5%, DDOG 0.5%, QCOM 0.4%
