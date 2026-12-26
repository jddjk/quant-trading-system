# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 7 | **Fingerprint:** `b919b44384678917`

**NAV: $102,088.46 (+2.09%)** | Cash $1,311.24

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.1% | 138.2% | 5.9% | 15.98 | nan | -0.0% | 9859.52 |
| SPY | 6.7% | 1411.0% | 19.7% | 13.53 | nan | -0.4% | 3712.59 |
| QQQ | 6.7% | 1450.2% | 30.4% | 9.06 | nan | -1.3% | 1117.26 |
| 60/40 | 3.7% | 358.2% | 10.5% | 13.88 | nan | -0.2% | 1654.21 |
| EW universe | 5.9% | 1024.5% | 22.3% | 10.79 | nan | -0.8% | 1222.25 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 527.203 | $81.13 | 41.9% |
| TQQQ | 243.543 | $54.49 | 13.0% |
| LULU | 24.446 | $96.18 | 2.3% |
| AVGO | 5.872 | $398.38 | 2.3% |
| GE | 6.465 | $360.12 | 2.3% |
| FTNT | 11.514 | $202.14 | 2.3% |
| CSCO | 17.356 | $133.23 | 2.3% |
| MA | 3.362 | $685.49 | 2.3% |
| NKE | 69.210 | $33.29 | 2.3% |
| SBUX | 21.586 | $106.66 | 2.3% |
| SNOW | 7.714 | $298.45 | 2.3% |
| MELI | 1.505 | $1,529.80 | 2.3% |
| ETN | 6.856 | $335.28 | 2.3% |
| V | 5.134 | $447.41 | 2.3% |
| AMGN | 4.821 | $476.44 | 2.2% |
| REGN | 2.187 | $1,049.51 | 2.2% |
| PLTR | 11.005 | $208.16 | 2.2% |
| TMO | 3.142 | $728.27 | 2.2% |
| GS | 2.775 | $819.19 | 2.2% |
| META | 3.078 | $736.89 | 2.2% |
| INTU | 7.603 | $284.41 | 2.1% |
| RKLB | 19.325 | $56.44 | 1.1% |

## Orders queued for next open

none
