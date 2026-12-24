# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $101,227.55 (+1.23%)** | Cash $15,445.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.2% | 10.4% | 24.0% | 0.53 | 0.87 | -7.7% | 1.35 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $90.76 | 13.8% |
| TLT | 130.651 | $79.88 | 10.3% |
| SHY | 86.318 | $81.07 | 6.9% |
| LQD | 33.961 | $102.92 | 3.5% |
| FTNT | 14.443 | $196.73 | 2.8% |
| CRWD | 10.880 | $253.46 | 2.7% |
| MU | 3.539 | $773.92 | 2.7% |
| AMD | 5.705 | $475.64 | 2.7% |
| MRVL | 16.748 | $161.53 | 2.7% |
| INTC | 47.503 | $56.87 | 2.7% |
| PANW | 5.171 | $492.88 | 2.5% |
| ASML | 1.880 | $1,350.00 | 2.5% |
| TXN | 8.617 | $291.86 | 2.5% |
| ABBV | 8.694 | $288.17 | 2.5% |
| ADI | 7.024 | $356.59 | 2.5% |
| AMAT | 8.309 | $299.95 | 2.5% |
| KO | 26.217 | $93.28 | 2.4% |
| AMGN | 5.234 | $466.96 | 2.4% |
| DE | 3.846 | $630.77 | 2.4% |
| CVX | 11.597 | $208.29 | 2.4% |
| XOM | 15.224 | $158.67 | 2.4% |
| MRK | 17.639 | $136.19 | 2.4% |
| COP | 17.760 | $135.24 | 2.4% |
| GILD | 14.552 | $161.51 | 2.3% |

## Orders queued for next open

none
