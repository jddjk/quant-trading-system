# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 2 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $100,495.80 (+0.50%)** | Cash $4,980.28

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| ZS | 32.575 | $194.92 | 6.3% |
| ON | 74.184 | $69.61 | 5.1% |
| KLAC | 33.577 | $152.99 | 5.1% |
| AMD | 9.944 | $515.21 | 5.1% |
| SNOW | 17.219 | $295.76 | 5.1% |
| MU | 6.969 | $725.11 | 5.0% |
| FTNT | 40.816 | $123.57 | 5.0% |
| DDOG | 28.260 | $178.40 | 5.0% |
| PANW | 15.401 | $326.36 | 5.0% |
| CRWD | 22.250 | $225.76 | 5.0% |
| REGN | 5.462 | $916.06 | 5.0% |
| CL | 50.803 | $98.09 | 5.0% |
| TMO | 6.930 | $718.20 | 5.0% |
| NOW | 49.727 | $99.61 | 4.9% |
| MELI | 3.307 | $1,490.24 | 4.9% |
| ISRG | 10.858 | $450.04 | 4.9% |
| DE | 6.319 | $687.64 | 4.3% |
| CSCO | 39.051 | $98.15 | 3.8% |
| MRVL | 18.097 | $154.39 | 2.8% |
| PLTR | 16.325 | $168.82 | 2.7% |

## Orders queued for next open

none
