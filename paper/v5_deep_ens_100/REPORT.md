# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $102,533.17 (+2.53%)** | Cash $-20.92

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
| SNOW | 20.474 | $291.14 | 5.8% |
| PANW | 17.839 | $330.89 | 5.8% |
| ZS | 29.268 | $199.04 | 5.7% |
| LULU | 49.067 | $112.53 | 5.4% |
| CRWD | 23.866 | $228.58 | 5.3% |
| ON | 78.088 | $69.11 | 5.3% |
| ADBE | 22.588 | $237.32 | 5.2% |
| QBTS | 466.853 | $11.47 | 5.2% |
| MU | 7.111 | $733.15 | 5.1% |
| CSCO | 52.356 | $98.65 | 5.0% |
| ETN | 14.368 | $359.30 | 5.0% |
| TMO | 7.151 | $721.63 | 5.0% |
| LMT | 8.733 | $588.19 | 5.0% |
| FTNT | 41.789 | $122.47 | 5.0% |
| CL | 51.414 | $97.94 | 4.9% |
| DDOG | 28.013 | $179.62 | 4.9% |
| MRK | 33.700 | $148.76 | 4.9% |
| AMGN | 10.749 | $465.23 | 4.9% |
| REGN | 5.421 | $919.96 | 4.9% |
| META | 2.733 | $641.37 | 1.7% |

## Orders queued for next open

none
