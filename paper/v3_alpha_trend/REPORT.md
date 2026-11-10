# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $102,104.70 (+2.10%)** | Cash $-20.87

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
| SNOW | 20.654 | $291.14 | 5.9% |
| QBTS | 523.791 | $11.47 | 5.9% |
| PANW | 17.899 | $330.89 | 5.8% |
| ZS | 29.692 | $199.04 | 5.8% |
| UNP | 19.797 | $297.01 | 5.8% |
| COP | 42.535 | $134.47 | 5.6% |
| LULU | 50.671 | $112.53 | 5.6% |
| ADBE | 22.978 | $237.32 | 5.3% |
| ON | 78.088 | $69.11 | 5.3% |
| TMO | 7.151 | $721.63 | 5.1% |
| LMT | 8.733 | $588.19 | 5.0% |
| META | 7.923 | $641.37 | 5.0% |
| JNJ | 17.986 | $282.11 | 5.0% |
| CL | 51.414 | $97.94 | 4.9% |
| DDOG | 28.013 | $179.62 | 4.9% |
| MRK | 33.700 | $148.76 | 4.9% |
| REGN | 5.421 | $919.96 | 4.9% |
| MU | 6.206 | $733.15 | 4.5% |
| NEE | 51.866 | $86.86 | 4.4% |
| ETN | 1.520 | $359.30 | 0.5% |

## Orders queued for next open

none
