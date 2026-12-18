# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $101,737.70 (+1.74%)** | Cash $15,094.72

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 16.8% | 25.1% | 0.72 | 1.21 | -7.7% | 2.17 |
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
| IEF | 154.135 | $91.17 | 13.8% |
| TLT | 130.651 | $80.58 | 10.3% |
| SHY | 86.318 | $81.36 | 6.9% |
| LQD | 33.961 | $103.45 | 3.5% |
| MU | 3.539 | $859.81 | 3.0% |
| MRVL | 16.748 | $176.68 | 2.9% |
| PANW | 6.348 | $465.99 | 2.9% |
| AMD | 5.705 | $507.18 | 2.8% |
| LRCX | 14.081 | $199.65 | 2.8% |
| INTC | 47.503 | $58.59 | 2.7% |
| AMAT | 8.309 | $326.57 | 2.7% |
| CRWD | 10.880 | $241.10 | 2.6% |
| FTNT | 14.443 | $179.48 | 2.5% |
| ADI | 7.024 | $362.86 | 2.5% |
| TXN | 8.617 | $290.88 | 2.5% |
| AMGN | 5.234 | $471.95 | 2.4% |
| KO | 26.217 | $92.79 | 2.4% |
| MRK | 17.639 | $137.89 | 2.4% |
| DE | 3.846 | $613.52 | 2.3% |
| LLY | 1.756 | $1,325.00 | 2.3% |
| XOM | 15.224 | $150.13 | 2.2% |
| CVX | 11.597 | $196.74 | 2.2% |
| COP | 17.760 | $127.07 | 2.2% |
| GILD | 14.552 | $154.56 | 2.2% |

## Orders queued for next open

none
