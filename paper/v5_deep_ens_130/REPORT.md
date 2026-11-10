# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `4158baa4526040b0`

**NAV: $102,321.40 (+2.32%)** | Cash $407.89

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
| SHY | 171.506 | $81.59 | 13.7% |
| SNOW | 20.475 | $291.14 | 5.8% |
| PANW | 17.839 | $330.89 | 5.8% |
| ZS | 29.269 | $199.04 | 5.7% |
| ON | 78.092 | $69.11 | 5.3% |
| QBTS | 466.873 | $11.47 | 5.2% |
| MU | 7.111 | $733.15 | 5.1% |
| ETN | 14.368 | $359.30 | 5.0% |
| FTNT | 41.790 | $122.47 | 5.0% |
| DRN | 483.515 | $10.53 | 5.0% |
| CL | 51.416 | $97.94 | 4.9% |
| DDOG | 28.014 | $179.62 | 4.9% |
| MRK | 33.701 | $148.76 | 4.9% |
| REGN | 5.421 | $919.96 | 4.9% |
| FAS | 27.623 | $175.62 | 4.7% |
| CURE | 23.406 | $176.05 | 4.0% |
| CRWD | 12.488 | $228.58 | 2.8% |
| ADBE | 10.441 | $237.32 | 2.4% |
| LABU | 9.625 | $245.11 | 2.3% |
| LULU | 7.515 | $112.53 | 0.8% |
| AMGN | 1.607 | $465.23 | 0.7% |
| CSCO | 5.766 | $98.65 | 0.6% |

## Orders queued for next open

none
