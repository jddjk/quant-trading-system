# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $103,510.66 (+3.51%)** | Cash $291.35

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.5% | 469.2% | 82.9% | 2.83 | 5.92 | -5.5% | 85.27 |
| SPY | 2.6% | 263.7% | 20.0% | 8.35 | 53.88 | -0.7% | 368.31 |
| QQQ | 3.6% | 502.0% | 33.0% | 6.62 | 22.50 | -1.5% | 330.40 |
| 60/40 | 0.8% | 46.8% | 14.0% | 5.28 | 77.37 | -0.8% | 56.87 |
| EW universe | 3.2% | 398.3% | 27.6% | 7.22 | 75.44 | -1.3% | 305.43 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| CRWD | 26.546 | $229.87 | 5.9% |
| MRK | 38.922 | $147.76 | 5.6% |
| ON | 78.091 | $71.06 | 5.4% |
| LRCX | 24.214 | $225.92 | 5.3% |
| SNOW | 17.966 | $298.70 | 5.2% |
| KLAC | 35.222 | $152.32 | 5.2% |
| FTNT | 41.790 | $127.22 | 5.1% |
| MCHP | 85.313 | $61.68 | 5.1% |
| CAT | 8.711 | $600.20 | 5.1% |
| REGN | 5.421 | $955.47 | 5.0% |
| DDOG | 28.014 | $184.46 | 5.0% |
| ETN | 14.368 | $352.97 | 4.9% |
| PANW | 15.654 | $322.66 | 4.9% |
| AMAT | 13.523 | $370.50 | 4.8% |
| CSCO | 52.358 | $95.64 | 4.8% |
| NOW | 49.200 | $100.66 | 4.8% |
| MELI | 3.281 | $1,491.49 | 4.7% |
| SHOP | 33.082 | $146.78 | 4.7% |
| ZS | 23.407 | $193.22 | 4.4% |
| MRVL | 15.791 | $156.76 | 2.4% |
| MS | 5.393 | $190.65 | 1.0% |
| MU | 0.761 | $778.31 | 0.6% |

## Orders queued for next open

MRK 5.9%, TMO 5.0%, GILD 5.0%, FTNT 5.0%, CL 5.0%, REGN 5.0%, MDLZ 5.0%, MELI 5.0%, MCHP 5.0%, VRTX 5.0%, CSCO 5.0%, ON 5.0%, ETN 5.0%, CAT 5.0%, AMGN 5.0%, ASML 5.0%, KLAC 5.0%, HON 5.0%, GOOGL 5.0%, T 3.1%, MS 1.0%
