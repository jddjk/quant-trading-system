# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $101,652.99 (+1.65%)** | Cash $15,445.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 13.3% | 23.3% | 0.62 | 1.00 | -7.7% | 1.73 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $90.73 | 13.8% |
| TLT | 130.651 | $79.67 | 10.2% |
| SHY | 86.318 | $81.13 | 6.9% |
| LQD | 33.961 | $103.04 | 3.4% |
| FTNT | 14.443 | $202.14 | 2.9% |
| CRWD | 10.880 | $259.64 | 2.8% |
| AMD | 5.705 | $481.10 | 2.7% |
| INTC | 47.503 | $57.07 | 2.7% |
| MU | 3.539 | $760.19 | 2.6% |
| MRVL | 16.748 | $160.61 | 2.6% |
| PANW | 5.171 | $500.95 | 2.5% |
| ABBV | 8.694 | $292.62 | 2.5% |
| TXN | 8.617 | $293.69 | 2.5% |
| ASML | 1.880 | $1,344.54 | 2.5% |
| ADI | 7.024 | $359.32 | 2.5% |
| AMGN | 5.234 | $476.44 | 2.5% |
| AMAT | 8.309 | $297.52 | 2.4% |
| KO | 26.217 | $94.07 | 2.4% |
| DE | 3.846 | $641.24 | 2.4% |
| MRK | 17.639 | $138.86 | 2.4% |
| XOM | 15.224 | $160.16 | 2.4% |
| CVX | 11.597 | $209.73 | 2.4% |
| COP | 17.760 | $136.24 | 2.4% |
| GILD | 14.552 | $163.33 | 2.3% |

## Orders queued for next open

none
