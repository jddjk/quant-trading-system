# Paper account: `v4_risk3_300`

RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `e462bfa3e5ff0d9e`

**NAV: $85,673.25 (-14.33%)** | Cash $-7.33

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -14.3% | -75.1% | 25.1% | -5.31 | -7.60 | -16.9% | -4.45 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 831.715 | $81.36 | 79.0% |
| CURE | 124.583 | $144.58 | 21.0% |

## Orders queued for next open

none
