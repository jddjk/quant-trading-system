# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $99,683.51 (-0.32%)** | Cash $14,150.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.3% | -2.7% | 18.9% | 0.09 | 0.15 | -6.6% | -0.41 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QQQ | 75.385 | $677.90 | 51.3% |
| IEF | 151.529 | $90.95 | 13.8% |
| TLT | 128.442 | $80.34 | 10.4% |
| SHY | 84.858 | $81.11 | 6.9% |
| LQD | 33.387 | $103.20 | 3.5% |

## Orders queued for next open

none
