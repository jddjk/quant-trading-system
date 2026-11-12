# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,287.65 (+1.29%)** | Cash $-25.23

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.3% | 401.3% | 29.6% | 8.01 | nan | -0.7% | 600.82 |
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
| SHY | 171.506 | $81.32 | 13.8% |
| SNOW | 20.654 | $295.76 | 6.0% |
| PANW | 17.899 | $326.36 | 5.8% |
| ZS | 29.692 | $194.92 | 5.7% |
| COP | 42.535 | $135.59 | 5.7% |
| QBTS | 523.791 | $10.48 | 5.4% |
| ADBE | 22.978 | $236.70 | 5.4% |
| ON | 78.088 | $69.61 | 5.4% |
| DRN | 483.515 | $10.49 | 5.0% |
| CL | 51.414 | $98.09 | 5.0% |
| DDOG | 28.013 | $178.40 | 4.9% |
| MRK | 33.700 | $148.05 | 4.9% |
| REGN | 5.421 | $916.06 | 4.9% |
| FAS | 27.623 | $178.50 | 4.9% |
| LULU | 44.667 | $110.37 | 4.9% |
| CURE | 23.406 | $177.61 | 4.1% |
| LMT | 5.929 | $603.12 | 3.5% |
| LABU | 9.625 | $236.32 | 2.2% |
| META | 2.113 | $641.39 | 1.3% |
| MU | 1.663 | $725.11 | 1.2% |

## Orders queued for next open

none
