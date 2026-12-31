# Paper account: `v4_risk3_300`

RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `e462bfa3e5ff0d9e`

**NAV: $87,421.12 (-12.58%)** | Cash $100.48

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -12.6% | -62.0% | 23.4% | -3.97 | -5.23 | -16.9% | -3.68 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 637.530 | $81.11 | 59.2% |
| DRN | 1847.772 | $10.73 | 22.7% |
| CURE | 101.537 | $155.45 | 18.1% |

## Orders queued for next open

none
