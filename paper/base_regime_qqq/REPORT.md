# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $99,685.46 (-0.31%)** | Cash $14,239.93

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.3% | -2.6% | 18.5% | -0.02 | -0.03 | -6.6% | -0.40 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QQQ | 75.385 | $677.99 | 51.3% |
| IEF | 151.529 | $90.72 | 13.8% |
| TLT | 128.442 | $79.98 | 10.3% |
| SHY | 84.858 | $81.05 | 6.9% |
| LQD | 33.387 | $102.97 | 3.4% |

## Orders queued for next open

QQQ 50.0%, IEF 14.0%, TLT 10.5%, SHY 7.0%, LQD 3.5%
