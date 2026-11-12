# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $101,744.85 (+1.74%)** | Cash $14,986.22

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 784.2% | 25.8% | 11.88 | nan | -0.3% | 2877.20 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $91.01 | 13.6% |
| TLT | 127.644 | $80.88 | 10.1% |
| SHY | 85.753 | $81.32 | 6.9% |
| LQD | 33.394 | $103.88 | 3.4% |
| AMD | 5.281 | $515.21 | 2.7% |
| ON | 39.044 | $69.61 | 2.7% |
| AMAT | 7.287 | $372.53 | 2.7% |
| KLAC | 17.611 | $152.99 | 2.6% |
| LRCX | 12.107 | $222.39 | 2.6% |
| MRVL | 17.391 | $154.39 | 2.6% |
| TXN | 8.902 | $300.52 | 2.6% |
| ADI | 6.775 | $393.30 | 2.6% |
| TSM | 6.536 | $396.48 | 2.5% |
| FTNT | 20.894 | $123.57 | 2.5% |
| MU | 3.555 | $725.11 | 2.5% |
| CSCO | 26.178 | $98.15 | 2.5% |
| CRWD | 11.371 | $225.76 | 2.5% |
| INTC | 43.968 | $58.13 | 2.5% |
| PANW | 7.827 | $326.36 | 2.5% |
| ASML | 1.693 | $1,507.85 | 2.5% |
| COP | 18.629 | $135.59 | 2.5% |
| XOM | 15.261 | $164.47 | 2.5% |
| DDOG | 14.006 | $178.40 | 2.5% |
| MRK | 16.850 | $148.05 | 2.5% |

## Orders queued for next open

none
