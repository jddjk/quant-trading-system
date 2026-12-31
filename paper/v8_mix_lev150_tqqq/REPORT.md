# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 9 | **Fingerprint:** `b919b44384678917`

**NAV: $101,654.24 (+1.65%)** | Cash $1,314.28

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 67.7% | 6.5% | 8.77 | 28.04 | -0.4% | 159.10 |
| SPY | 6.1% | 547.2% | 19.4% | 9.61 | 125.69 | -0.5% | 1022.93 |
| QQQ | 5.8% | 487.8% | 28.2% | 6.42 | 22.21 | -1.3% | 375.85 |
| 60/40 | 3.3% | 174.0% | 10.7% | 9.30 | 90.55 | -0.4% | 411.40 |
| EW universe | 5.6% | 451.8% | 20.1% | 8.53 | 29.52 | -0.8% | 573.22 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 527.203 | $81.11 | 42.1% |
| TQQQ | 243.543 | $53.01 | 12.7% |
| FTNT | 11.514 | $208.01 | 2.4% |
| LULU | 24.446 | $97.78 | 2.4% |
| CSCO | 17.356 | $134.95 | 2.3% |
| SNOW | 7.714 | $303.62 | 2.3% |
| AVGO | 5.872 | $397.98 | 2.3% |
| SBUX | 21.586 | $107.82 | 2.3% |
| NKE | 69.210 | $33.42 | 2.3% |
| AMGN | 4.821 | $476.59 | 2.3% |
| MA | 3.362 | $683.18 | 2.3% |
| PLTR | 11.005 | $208.53 | 2.3% |
| V | 5.134 | $446.89 | 2.3% |
| TMO | 3.142 | $729.65 | 2.3% |
| REGN | 2.187 | $1,048.05 | 2.3% |
| GE | 6.465 | $354.47 | 2.3% |
| ETN | 6.856 | $333.16 | 2.2% |
| GS | 2.775 | $813.62 | 2.2% |
| MELI | 1.505 | $1,493.68 | 2.2% |
| META | 3.078 | $722.07 | 2.2% |
| INTU | 7.603 | $277.85 | 2.1% |
| RKLB | 19.325 | $53.67 | 1.0% |

## Orders queued for next open

none
