# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $102,015.32 (+2.02%)** | Cash $15,446.43

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.0% | 15.9% | 22.9% | 0.73 | 1.16 | -7.7% | 2.07 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.6% | 0.99 | 1.73 | -10.8% | 2.66 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $90.72 | 13.7% |
| TLT | 130.651 | $79.67 | 10.2% |
| SHY | 86.318 | $81.12 | 6.9% |
| LQD | 33.961 | $102.92 | 3.4% |
| FTNT | 14.443 | $202.79 | 2.9% |
| CRWD | 10.880 | $259.28 | 2.8% |
| INTC | 47.503 | $58.44 | 2.7% |
| AMD | 5.705 | $484.13 | 2.7% |
| MRVL | 16.748 | $161.91 | 2.7% |
| MU | 3.539 | $746.26 | 2.6% |
| ASML | 1.880 | $1,402.11 | 2.6% |
| PANW | 5.171 | $500.11 | 2.5% |
| ABBV | 8.694 | $293.21 | 2.5% |
| ADI | 7.024 | $362.43 | 2.5% |
| TXN | 8.617 | $295.19 | 2.5% |
| AMAT | 8.309 | $303.99 | 2.5% |
| KO | 26.217 | $94.86 | 2.4% |
| AMGN | 5.234 | $474.83 | 2.4% |
| CVX | 11.597 | $213.21 | 2.4% |
| DE | 3.846 | $639.28 | 2.4% |
| XOM | 15.224 | $161.40 | 2.4% |
| COP | 17.760 | $137.63 | 2.4% |
| MRK | 17.639 | $138.22 | 2.4% |
| GILD | 14.552 | $165.60 | 2.4% |

## Orders queued for next open

none
