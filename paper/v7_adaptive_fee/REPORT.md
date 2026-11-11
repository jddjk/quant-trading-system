# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 1 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $100,000.00 (+0.00%)** | Cash $100,000.00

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
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| (cash only) | | | |

## Orders queued for next open

ZS 6.4%, DDOG 5.0%, FTNT 5.0%, REGN 5.0%, AMD 5.0%, SNOW 5.0%, PANW 5.0%, ON 5.0%, MU 5.0%, CRWD 5.0%, TMO 5.0%, CL 5.0%, KLAC 5.0%, SHOP 5.0%, ISRG 5.0%, MELI 5.0%, NOW 5.0%, DE 4.3%, CSCO 3.8%, PLTR 2.7%, MRVL 2.7%
