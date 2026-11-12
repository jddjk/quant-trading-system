# Paper account: `v4_risk3_300`

RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `e462bfa3e5ff0d9e`

**NAV: $102,046.29 (+2.05%)** | Cash $-50.05

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.0% | 1183.7% | 23.1% | 15.34 | nan | -0.0% | 218808.05 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| DRN | 2417.575 | $10.49 | 24.9% |
| FAS | 138.115 | $178.50 | 24.2% |
| CURE | 117.030 | $177.61 | 20.4% |
| SHY | 245.008 | $81.32 | 19.5% |
| LABU | 48.124 | $236.32 | 11.1% |

## Orders queued for next open

none
