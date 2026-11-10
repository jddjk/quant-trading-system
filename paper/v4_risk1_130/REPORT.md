# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,968.75 (+1.97%)** | Cash $-25.23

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
| SNOW | 20.654 | $291.14 | 5.9% |
| QBTS | 523.791 | $11.47 | 5.9% |
| PANW | 17.899 | $330.89 | 5.8% |
| ZS | 29.692 | $199.04 | 5.8% |
| COP | 42.535 | $134.47 | 5.6% |
| ADBE | 22.978 | $237.32 | 5.3% |
| ON | 78.088 | $69.11 | 5.3% |
| DRN | 483.515 | $10.53 | 5.0% |
| CL | 51.414 | $97.94 | 4.9% |
| DDOG | 28.013 | $179.62 | 4.9% |
| LULU | 44.667 | $112.53 | 4.9% |
| MRK | 33.700 | $148.76 | 4.9% |
| REGN | 5.421 | $919.96 | 4.9% |
| FAS | 27.623 | $175.62 | 4.8% |
| CURE | 23.406 | $176.05 | 4.0% |
| LMT | 5.929 | $588.19 | 3.4% |
| LABU | 9.625 | $245.11 | 2.3% |
| META | 2.113 | $641.37 | 1.3% |
| MU | 1.663 | $733.15 | 1.2% |

## Orders queued for next open

none
