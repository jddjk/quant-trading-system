# Paper account: `v5_deep_100`

Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `1f6f4b9d626eece2`

**NAV: $103,353.06 (+3.35%)** | Cash $275.55

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.9, VIX/VIX3M 0.96, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.97, shift (Mahalanobis^2) 11.5
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| CRWD | 26.546 | $228.58 | 5.9% |
| MRK | 38.922 | $148.76 | 5.6% |
| ON | 78.091 | $69.11 | 5.2% |
| LRCX | 24.214 | $221.31 | 5.2% |
| KLAC | 35.222 | $151.38 | 5.2% |
| MCHP | 85.313 | $61.50 | 5.1% |
| SNOW | 17.966 | $291.14 | 5.1% |
| CAT | 8.711 | $598.88 | 5.0% |
| PANW | 15.654 | $330.89 | 5.0% |
| CSCO | 52.358 | $98.65 | 5.0% |
| ETN | 14.368 | $359.30 | 5.0% |
| FTNT | 41.790 | $122.47 | 5.0% |
| NOW | 49.200 | $102.76 | 4.9% |
| DDOG | 28.014 | $179.62 | 4.9% |
| SHOP | 33.082 | $152.06 | 4.9% |
| MELI | 3.281 | $1,532.68 | 4.9% |
| AMAT | 13.523 | $370.55 | 4.8% |
| REGN | 5.421 | $919.96 | 4.8% |
| ZS | 23.407 | $199.04 | 4.5% |
| MRVL | 15.791 | $154.60 | 2.4% |
| MS | 5.393 | $187.10 | 1.0% |
| MU | 0.761 | $733.15 | 0.5% |

## Orders queued for next open

none
