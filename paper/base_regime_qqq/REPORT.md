# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $99,617.60 (-0.38%)** | Cash $15,214.21

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -3.0% | 18.1% | -0.06 | -0.10 | -6.6% | -0.45 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QQQ | 73.931 | $677.26 | 50.3% |
| IEF | 151.529 | $90.75 | 13.8% |
| TLT | 128.442 | $79.89 | 10.3% |
| SHY | 84.858 | $81.08 | 6.9% |
| LQD | 33.387 | $103.03 | 3.5% |

## Orders queued for next open

none
