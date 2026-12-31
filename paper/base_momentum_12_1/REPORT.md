# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $99,075.44 (-0.92%)** | Cash $15,446.43

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.9% | -6.5% | 23.9% | -0.16 | -0.24 | -7.7% | -0.84 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $90.51 | 14.1% |
| TLT | 130.651 | $79.45 | 10.5% |
| SHY | 86.318 | $81.11 | 7.1% |
| LQD | 33.961 | $102.78 | 3.5% |
| FTNT | 14.443 | $208.01 | 3.0% |
| CRWD | 10.880 | $263.13 | 2.9% |
| INTC | 47.503 | $57.50 | 2.8% |
| MRVL | 16.748 | $159.62 | 2.7% |
| PANW | 5.171 | $507.71 | 2.6% |
| ASML | 1.880 | $1,375.28 | 2.6% |
| ABBV | 8.694 | $295.04 | 2.6% |
| MU | 3.539 | $712.35 | 2.5% |
| ADI | 7.024 | $358.64 | 2.5% |
| TXN | 8.617 | $292.01 | 2.5% |
| CVX | 11.597 | $215.13 | 2.5% |
| AMGN | 5.234 | $476.59 | 2.5% |
| KO | 26.217 | $94.70 | 2.5% |
| XOM | 15.224 | $162.84 | 2.5% |
| COP | 17.760 | $139.56 | 2.5% |
| AMAT | 8.309 | $298.04 | 2.5% |
| DE | 3.846 | $636.11 | 2.5% |
| MRK | 17.639 | $138.08 | 2.5% |
| GILD | 14.552 | $165.89 | 2.4% |

## Orders queued for next open

MU 4.8%, PANW 4.8%, CRWD 4.8%, FTNT 4.8%, MRVL 4.8%, TXN 4.8%, INTC 4.8%, COP 4.8%, CVX 4.8%, AMGN 4.8%, GILD 4.8%, KO 4.8%, DE 4.8%, XOM 4.8%, JNJ 4.8%, MRK 4.8%, AAPL 4.8%, SBUX 4.8%, ABBV 4.8%, COST 4.8%, IEF 0.0%, TLT 0.0%, LQD 0.0%, SHY 0.0%
