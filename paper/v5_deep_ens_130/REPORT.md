# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `4158baa4526040b0`

**NAV: $101,556.52 (+1.56%)** | Cash $423.70

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.6% | 600.1% | 34.4% | 7.87 | nan | -0.7% | 802.84 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 171.506 | $81.32 | 13.7% |
| SNOW | 20.475 | $295.76 | 6.0% |
| PANW | 17.839 | $326.36 | 5.7% |
| ZS | 29.269 | $194.92 | 5.6% |
| ON | 78.092 | $69.61 | 5.4% |
| FTNT | 41.790 | $123.57 | 5.1% |
| MU | 7.111 | $725.11 | 5.1% |
| ETN | 14.368 | $354.22 | 5.0% |
| DRN | 483.515 | $10.49 | 5.0% |
| CL | 51.416 | $98.09 | 5.0% |
| DDOG | 28.014 | $178.40 | 4.9% |
| MRK | 33.701 | $148.05 | 4.9% |
| REGN | 5.421 | $916.06 | 4.9% |
| FAS | 27.623 | $178.50 | 4.9% |
| QBTS | 466.873 | $10.48 | 4.8% |
| CURE | 23.406 | $177.61 | 4.1% |
| CRWD | 12.488 | $225.76 | 2.8% |
| ADBE | 10.441 | $236.70 | 2.4% |
| LABU | 9.625 | $236.32 | 2.2% |
| LULU | 7.515 | $110.37 | 0.8% |
| AMGN | 1.607 | $465.23 | 0.7% |
| CSCO | 5.766 | $98.15 | 0.6% |

## Orders queued for next open

none
