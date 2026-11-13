# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $101,694.88 (+1.69%)** | Cash $14,991.42

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 310.3% | 16.7% | 12.61 | nan | -0.6% | 480.12 |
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
| QQQ | 75.456 | $690.38 | 51.2% |
| IEF | 152.157 | $90.94 | 13.6% |
| TLT | 127.644 | $80.92 | 10.2% |
| SHY | 85.753 | $81.31 | 6.9% |
| LQD | 33.394 | $103.96 | 3.4% |

## Orders queued for next open

none
