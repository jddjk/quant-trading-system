# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $101,380.22 (+1.38%)** | Cash $5,083.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.4% | 10.1% | 24.4% | 0.48 | 0.75 | -7.7% | 1.31 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| FTNT | 22.829 | $214.82 | 4.8% |
| PANW | 9.372 | $522.92 | 4.8% |
| CRWD | 17.851 | $272.10 | 4.8% |
| SBUX | 45.159 | $107.37 | 4.8% |
| COST | 4.597 | $1,053.83 | 4.8% |
| COP | 34.913 | $138.39 | 4.8% |
| XOM | 29.837 | $161.81 | 4.8% |
| KO | 51.249 | $94.11 | 4.8% |
| CVX | 22.613 | $213.12 | 4.8% |
| JNJ | 18.673 | $257.93 | 4.8% |
| MRK | 35.097 | $137.20 | 4.7% |
| AAPL | 14.157 | $339.98 | 4.7% |
| GILD | 29.209 | $164.59 | 4.7% |
| AMGN | 10.165 | $472.89 | 4.7% |
| DE | 7.648 | $627.68 | 4.7% |
| ABBV | 16.440 | $291.99 | 4.7% |
| MRVL | 30.247 | $157.96 | 4.7% |
| INTC | 83.862 | $56.57 | 4.7% |
| TXN | 16.489 | $287.08 | 4.7% |
| MU | 6.765 | $698.22 | 4.7% |

## Orders queued for next open

none
