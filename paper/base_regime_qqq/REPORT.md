# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $97,088.87 (-2.91%)** | Cash $14,150.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.9% | -24.1% | 18.4% | -1.43 | -2.28 | -6.6% | -3.65 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QQQ | 75.385 | $638.94 | 49.6% |
| IEF | 151.529 | $91.79 | 14.3% |
| TLT | 128.442 | $81.64 | 10.8% |
| SHY | 84.858 | $81.50 | 7.1% |
| LQD | 33.387 | $103.65 | 3.6% |

## Orders queued for next open

none
