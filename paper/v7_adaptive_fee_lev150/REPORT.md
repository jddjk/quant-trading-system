# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 2 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $100,630.35 (+0.63%)** | Cash $3,730.17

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
| TQQQ | 446.668 | $56.56 | 25.1% |
| ZS | 24.431 | $194.92 | 4.7% |
| ON | 55.638 | $69.61 | 3.8% |
| KLAC | 25.183 | $152.99 | 3.8% |
| AMD | 7.458 | $515.21 | 3.8% |
| SNOW | 12.914 | $295.76 | 3.8% |
| MU | 5.227 | $725.11 | 3.8% |
| FTNT | 30.612 | $123.57 | 3.8% |
| DDOG | 21.195 | $178.40 | 3.8% |
| PANW | 11.551 | $326.36 | 3.7% |
| CRWD | 16.687 | $225.76 | 3.7% |
| REGN | 4.097 | $916.06 | 3.7% |
| CL | 38.102 | $98.09 | 3.7% |
| TMO | 5.198 | $718.20 | 3.7% |
| NOW | 37.295 | $99.61 | 3.7% |
| MELI | 2.480 | $1,490.24 | 3.7% |
| ISRG | 8.144 | $450.04 | 3.6% |
| DE | 4.739 | $687.64 | 3.2% |
| CSCO | 29.288 | $98.15 | 2.9% |
| MRVL | 13.573 | $154.39 | 2.1% |
| PLTR | 12.244 | $168.82 | 2.1% |

## Orders queued for next open

none
