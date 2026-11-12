# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $101,755.74 (+1.76%)** | Cash $-5.12

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.8% | 796.2% | 36.9% | 8.04 | nan | -0.8% | 1050.15 |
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
| SNOW | 20.474 | $295.76 | 6.0% |
| PANW | 17.839 | $326.36 | 5.7% |
| ZS | 29.268 | $194.92 | 5.6% |
| ON | 78.088 | $69.61 | 5.3% |
| LULU | 49.067 | $110.37 | 5.3% |
| CRWD | 23.866 | $225.76 | 5.3% |
| ADBE | 22.588 | $236.70 | 5.3% |
| LMT | 8.733 | $603.12 | 5.2% |
| FTNT | 41.789 | $123.57 | 5.1% |
| MU | 7.111 | $725.11 | 5.1% |
| CSCO | 52.356 | $98.15 | 5.1% |
| TMO | 7.151 | $718.20 | 5.0% |
| ETN | 14.368 | $354.22 | 5.0% |
| CL | 51.414 | $98.09 | 5.0% |
| AMGN | 10.749 | $465.23 | 4.9% |
| DDOG | 28.013 | $178.40 | 4.9% |
| MRK | 33.700 | $148.05 | 4.9% |
| REGN | 5.421 | $916.06 | 4.9% |
| QBTS | 466.853 | $10.48 | 4.8% |
| META | 2.733 | $641.39 | 1.7% |

## Orders queued for next open

none
