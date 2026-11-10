# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $102,022.94 (+2.02%)** | Cash $14,986.22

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
| IEF | 152.157 | $91.80 | 13.7% |
| TLT | 127.644 | $81.96 | 10.3% |
| SHY | 85.753 | $81.59 | 6.9% |
| LQD | 33.394 | $104.67 | 3.4% |
| AMAT | 7.287 | $370.55 | 2.6% |
| ON | 39.044 | $69.11 | 2.6% |
| MRVL | 17.391 | $154.60 | 2.6% |
| AMD | 5.281 | $508.58 | 2.6% |
| LRCX | 12.107 | $221.31 | 2.6% |
| ADI | 6.775 | $394.66 | 2.6% |
| KLAC | 17.611 | $151.38 | 2.6% |
| TXN | 8.902 | $295.73 | 2.6% |
| INTC | 43.968 | $59.37 | 2.6% |
| MU | 3.555 | $733.15 | 2.6% |
| CRWD | 11.371 | $228.58 | 2.5% |
| PANW | 7.827 | $330.89 | 2.5% |
| CSCO | 26.178 | $98.65 | 2.5% |
| ASML | 1.693 | $1,513.25 | 2.5% |
| FTNT | 20.894 | $122.47 | 2.5% |
| TSM | 6.536 | $388.62 | 2.5% |
| DDOG | 14.006 | $179.62 | 2.5% |
| XOM | 15.261 | $164.73 | 2.5% |
| MRK | 16.850 | $148.76 | 2.5% |
| COP | 18.629 | $134.47 | 2.5% |

## Orders queued for next open

none
