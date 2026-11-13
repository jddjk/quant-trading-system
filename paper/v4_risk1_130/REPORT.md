# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $102,550.97 (+2.55%)** | Cash $-25.23

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.6% | 729.7% | 21.6% | 12.94 | nan | -0.7% | 1092.49 |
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
| SHY | 171.506 | $81.31 | 13.6% |
| SNOW | 20.654 | $301.22 | 6.1% |
| PANW | 17.899 | $334.47 | 5.8% |
| COP | 42.535 | $137.86 | 5.7% |
| ZS | 29.692 | $193.79 | 5.6% |
| ON | 78.088 | $73.62 | 5.6% |
| QBTS | 523.791 | $10.65 | 5.4% |
| ADBE | 22.978 | $237.60 | 5.3% |
| REGN | 5.421 | $959.41 | 5.1% |
| DDOG | 28.013 | $184.38 | 5.0% |
| DRN | 483.515 | $10.47 | 4.9% |
| CL | 51.414 | $98.00 | 4.9% |
| FAS | 27.623 | $181.49 | 4.9% |
| MRK | 33.700 | $147.18 | 4.8% |
| LULU | 44.667 | $107.45 | 4.7% |
| CURE | 23.406 | $177.61 | 4.1% |
| LMT | 5.929 | $610.05 | 3.5% |
| LABU | 9.625 | $241.75 | 2.3% |
| MU | 1.663 | $811.30 | 1.3% |
| META | 2.113 | $628.77 | 1.3% |

## Orders queued for next open

none
