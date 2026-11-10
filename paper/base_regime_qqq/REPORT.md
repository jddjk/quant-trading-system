# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $101,173.93 (+1.17%)** | Cash $14,991.42

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.9, VIX/VIX3M 0.96, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.97, shift (Mahalanobis^2) 11.5
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| QQQ | 75.456 | $679.35 | 50.7% |
| IEF | 152.157 | $91.80 | 13.8% |
| TLT | 127.644 | $81.96 | 10.3% |
| SHY | 85.753 | $81.59 | 6.9% |
| LQD | 33.394 | $104.67 | 3.5% |

## Orders queued for next open

none
