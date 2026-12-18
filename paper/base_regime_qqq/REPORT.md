# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $98,984.93 (-1.02%)** | Cash $14,150.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.0% | -8.8% | 19.1% | -0.36 | -0.61 | -6.6% | -1.33 |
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
| QQQ | 75.385 | $667.39 | 50.8% |
| IEF | 151.529 | $91.17 | 14.0% |
| TLT | 128.442 | $80.58 | 10.5% |
| SHY | 84.858 | $81.36 | 7.0% |
| LQD | 33.387 | $103.45 | 3.5% |

## Orders queued for next open

none
