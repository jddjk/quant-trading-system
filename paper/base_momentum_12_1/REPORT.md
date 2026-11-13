# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $104,069.18 (+4.07%)** | Cash $14,986.22

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.1% | 2751.4% | 22.3% | 19.01 | nan | -0.3% | 10094.27 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $90.94 | 13.3% |
| TLT | 127.644 | $80.92 | 9.9% |
| SHY | 85.753 | $81.31 | 6.7% |
| LQD | 33.394 | $103.96 | 3.3% |
| MRVL | 17.391 | $168.80 | 2.8% |
| AMD | 5.281 | $552.90 | 2.8% |
| MU | 3.555 | $811.30 | 2.8% |
| AMAT | 7.287 | $395.08 | 2.8% |
| ON | 39.044 | $73.62 | 2.8% |
| LRCX | 12.107 | $235.88 | 2.7% |
| KLAC | 17.611 | $161.01 | 2.7% |
| ADI | 6.775 | $409.08 | 2.7% |
| TXN | 8.902 | $309.81 | 2.7% |
| INTC | 43.968 | $62.50 | 2.6% |
| TSM | 6.536 | $413.35 | 2.6% |
| FTNT | 20.894 | $128.10 | 2.6% |
| CSCO | 26.178 | $100.76 | 2.5% |
| PANW | 7.827 | $334.47 | 2.5% |
| CRWD | 11.371 | $229.06 | 2.5% |
| ASML | 1.693 | $1,534.42 | 2.5% |
| DDOG | 14.006 | $184.38 | 2.5% |
| COP | 18.629 | $137.86 | 2.5% |
| XOM | 15.261 | $166.71 | 2.4% |
| MRK | 16.850 | $147.18 | 2.4% |

## Orders queued for next open

none
