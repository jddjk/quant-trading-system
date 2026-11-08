# Paper account: `base_regime_qqq`

Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-06 |
**Trading days:** 1 | **Fingerprint:** `fdbb15da9ea0529d`

**NAV: $100,000.00 (+0.00%)** | Cash $100,000.00

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: VIX > 25; VIX term inversion; BOCPD changepoint + falling market
* VIX 25.6, VIX/VIX3M 1.04, SPY vs 200d +1.1%,
  BOCPD short-run prob 0.98, shift (Mahalanobis^2) 10.1
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| (cash only) | | | |

## Orders queued for next open

QQQ 50.0%, IEF 14.0%, TLT 10.5%, SHY 7.0%, LQD 3.5%
