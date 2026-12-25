# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $101,740.28 (+1.74%)** | Cash $15,445.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 14.6% | 23.6% | 0.68 | 1.10 | -7.7% | 1.89 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $90.75 | 13.7% |
| TLT | 130.651 | $79.89 | 10.3% |
| SHY | 86.318 | $81.08 | 6.9% |
| LQD | 33.961 | $103.03 | 3.4% |
| FTNT | 14.443 | $199.41 | 2.8% |
| CRWD | 10.880 | $257.07 | 2.7% |
| AMD | 5.705 | $487.62 | 2.7% |
| MRVL | 16.748 | $164.58 | 2.7% |
| INTC | 47.503 | $58.00 | 2.7% |
| MU | 3.539 | $771.03 | 2.7% |
| PANW | 5.171 | $496.60 | 2.5% |
| ASML | 1.880 | $1,365.01 | 2.5% |
| ADI | 7.024 | $362.62 | 2.5% |
| TXN | 8.617 | $293.70 | 2.5% |
| ABBV | 8.694 | $290.74 | 2.5% |
| AMAT | 8.309 | $302.12 | 2.5% |
| AMGN | 5.234 | $473.88 | 2.4% |
| DE | 3.846 | $638.08 | 2.4% |
| KO | 26.217 | $93.59 | 2.4% |
| MRK | 17.639 | $137.88 | 2.4% |
| XOM | 15.224 | $159.18 | 2.4% |
| CVX | 11.597 | $208.50 | 2.4% |
| COP | 17.760 | $135.37 | 2.4% |
| GILD | 14.552 | $161.97 | 2.3% |

## Orders queued for next open

none
