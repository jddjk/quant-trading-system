# Paper account: `v4_risk3_300`

RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `e462bfa3e5ff0d9e`

**NAV: $102,669.77 (+2.67%)** | Cash $-50.05

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.7% | 814.5% | 16.8% | 16.97 | nan | -0.0% | 150563.16 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| DRN | 2417.575 | $10.47 | 24.7% |
| FAS | 138.115 | $181.49 | 24.4% |
| CURE | 117.030 | $177.61 | 20.2% |
| SHY | 245.008 | $81.31 | 19.4% |
| LABU | 48.124 | $241.75 | 11.3% |

## Orders queued for next open

none
