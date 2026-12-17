# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $99,785.51 (-0.21%)** | Cash $15,094.72

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.2% | -2.0% | 24.9% | -0.02 | -0.03 | -7.7% | -0.26 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $91.79 | 14.2% |
| TLT | 130.651 | $81.64 | 10.7% |
| SHY | 86.318 | $81.50 | 7.1% |
| LQD | 33.961 | $103.65 | 3.5% |
| PANW | 6.348 | $455.27 | 2.9% |
| MU | 3.539 | $801.79 | 2.8% |
| MRVL | 16.748 | $159.15 | 2.7% |
| LRCX | 14.081 | $184.87 | 2.6% |
| AMD | 5.705 | $454.45 | 2.6% |
| CRWD | 10.880 | $235.13 | 2.6% |
| INTC | 47.503 | $53.65 | 2.6% |
| AMAT | 8.309 | $304.90 | 2.5% |
| FTNT | 14.443 | $174.13 | 2.5% |
| AMGN | 5.234 | $466.91 | 2.4% |
| KO | 26.217 | $93.14 | 2.4% |
| ADI | 7.024 | $339.24 | 2.4% |
| MRK | 17.639 | $134.27 | 2.4% |
| TXN | 8.617 | $273.26 | 2.4% |
| LLY | 1.756 | $1,331.11 | 2.3% |
| DE | 3.846 | $604.01 | 2.3% |
| GILD | 14.552 | $155.24 | 2.3% |
| XOM | 15.224 | $146.90 | 2.2% |
| CVX | 11.597 | $192.81 | 2.2% |
| COP | 17.760 | $123.54 | 2.2% |

## Orders queued for next open

none
