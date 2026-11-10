# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $102,330.18 (+2.33%)** | Cash $-37.89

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
| DRN | 1450.545 | $10.53 | 14.9% |
| FAS | 82.869 | $175.62 | 14.2% |
| CURE | 70.218 | $176.05 | 12.1% |
| SHY | 147.005 | $81.59 | 11.7% |
| LABU | 28.874 | $245.11 | 6.9% |
| SNOW | 20.654 | $291.14 | 5.9% |
| QBTS | 523.791 | $11.47 | 5.9% |
| ZS | 29.692 | $199.04 | 5.8% |
| PANW | 17.361 | $330.89 | 5.6% |
| CL | 51.414 | $97.94 | 4.9% |
| DDOG | 28.013 | $179.62 | 4.9% |
| REGN | 5.421 | $919.96 | 4.9% |
| ON | 34.399 | $69.11 | 2.3% |

## Orders queued for next open

none
