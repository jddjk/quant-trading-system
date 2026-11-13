# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $105,742.05 (+5.74%)** | Cash $291.35

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 5.7% | 10784.5% | 110.8% | 5.06 | nan | -5.5% | 1959.94 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| CRWD | 26.546 | $229.06 | 5.8% |
| ON | 78.091 | $73.62 | 5.4% |
| MRK | 38.922 | $147.18 | 5.4% |
| LRCX | 24.214 | $235.88 | 5.4% |
| KLAC | 35.222 | $161.01 | 5.4% |
| SNOW | 17.966 | $301.22 | 5.1% |
| FTNT | 41.790 | $128.10 | 5.1% |
| AMAT | 13.523 | $395.08 | 5.1% |
| MCHP | 85.313 | $62.13 | 5.0% |
| CSCO | 52.358 | $100.76 | 5.0% |
| CAT | 8.711 | $601.61 | 5.0% |
| PANW | 15.654 | $334.47 | 5.0% |
| REGN | 5.421 | $959.41 | 4.9% |
| ETN | 14.368 | $360.62 | 4.9% |
| DDOG | 28.014 | $184.38 | 4.9% |
| NOW | 49.200 | $102.76 | 4.8% |
| MELI | 3.281 | $1,512.02 | 4.7% |
| SHOP | 33.082 | $149.26 | 4.7% |
| ZS | 23.407 | $193.79 | 4.3% |
| MRVL | 15.791 | $168.80 | 2.5% |
| MS | 5.393 | $190.61 | 1.0% |
| MU | 0.761 | $811.30 | 0.6% |

## Orders queued for next open

none
