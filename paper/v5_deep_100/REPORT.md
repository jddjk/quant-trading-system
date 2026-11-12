# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $97,666.10 (-2.33%)** | Cash $291.35

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.3% | -94.9% | 99.4% | -2.32 | nan | -5.5% | -17.25 |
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
| CRWD | 26.546 | $225.76 | 6.1% |
| MRK | 38.922 | $148.05 | 5.9% |
| ON | 78.091 | $69.61 | 5.6% |
| KLAC | 35.222 | $152.99 | 5.5% |
| LRCX | 24.214 | $222.39 | 5.5% |
| SNOW | 17.966 | $295.76 | 5.4% |
| FTNT | 41.790 | $123.57 | 5.3% |
| MCHP | 85.313 | $60.33 | 5.3% |
| CSCO | 52.358 | $98.15 | 5.3% |
| PANW | 15.654 | $326.36 | 5.2% |
| CAT | 8.711 | $584.57 | 5.2% |
| ETN | 14.368 | $354.22 | 5.2% |
| AMAT | 13.523 | $372.53 | 5.2% |
| DDOG | 28.014 | $178.40 | 5.1% |
| REGN | 5.421 | $916.06 | 5.1% |
| NOW | 49.200 | $99.61 | 5.0% |
| MELI | 3.281 | $1,490.24 | 5.0% |
| ZS | 23.407 | $194.92 | 4.7% |
| MRVL | 15.791 | $154.39 | 2.5% |
| MS | 5.393 | $187.56 | 1.0% |
| MU | 0.761 | $725.11 | 0.6% |

## Orders queued for next open

none
