# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $102,201.04 (+2.20%)** | Cash $15,094.72

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.2% | 20.8% | 24.7% | 0.96 | 1.59 | -7.7% | 2.70 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $90.95 | 13.7% |
| TLT | 130.651 | $80.34 | 10.3% |
| SHY | 86.318 | $81.11 | 6.9% |
| LQD | 33.961 | $103.20 | 3.4% |
| PANW | 6.348 | $487.45 | 3.0% |
| MRVL | 16.748 | $175.20 | 2.9% |
| AMD | 5.705 | $512.84 | 2.9% |
| MU | 3.539 | $806.37 | 2.8% |
| INTC | 47.503 | $58.80 | 2.7% |
| LRCX | 14.081 | $197.18 | 2.7% |
| CRWD | 10.880 | $255.14 | 2.7% |
| FTNT | 14.443 | $189.82 | 2.7% |
| AMAT | 8.309 | $328.26 | 2.7% |
| TXN | 8.617 | $299.90 | 2.5% |
| ADI | 7.024 | $367.15 | 2.5% |
| AMGN | 5.234 | $475.54 | 2.4% |
| KO | 26.217 | $93.38 | 2.4% |
| MRK | 17.639 | $136.02 | 2.3% |
| DE | 3.846 | $622.73 | 2.3% |
| XOM | 15.224 | $154.31 | 2.3% |
| CVX | 11.597 | $200.57 | 2.3% |
| LLY | 1.756 | $1,315.00 | 2.3% |
| COP | 17.760 | $129.81 | 2.3% |
| GILD | 14.552 | $156.56 | 2.2% |

## Orders queued for next open

none
