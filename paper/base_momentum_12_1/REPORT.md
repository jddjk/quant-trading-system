# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $102,076.04 (+2.08%)** | Cash $15,094.72

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.1% | 18.8% | 24.3% | 0.83 | 1.34 | -7.7% | 2.44 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 154.135 | $90.72 | 13.7% |
| TLT | 130.651 | $79.98 | 10.2% |
| SHY | 86.318 | $81.05 | 6.9% |
| LQD | 33.961 | $102.97 | 3.4% |
| PANW | 6.348 | $493.26 | 3.1% |
| MRVL | 16.748 | $174.90 | 2.9% |
| AMD | 5.705 | $504.94 | 2.8% |
| MU | 3.539 | $800.00 | 2.8% |
| FTNT | 14.443 | $195.13 | 2.8% |
| INTC | 47.503 | $59.20 | 2.8% |
| CRWD | 10.880 | $256.12 | 2.7% |
| LRCX | 14.081 | $191.13 | 2.6% |
| AMAT | 8.309 | $317.75 | 2.6% |
| ADI | 7.024 | $368.22 | 2.5% |
| TXN | 8.617 | $299.03 | 2.5% |
| AMGN | 5.234 | $470.13 | 2.4% |
| KO | 26.217 | $92.78 | 2.4% |
| DE | 3.846 | $627.04 | 2.4% |
| MRK | 17.639 | $136.08 | 2.4% |
| XOM | 15.224 | $155.90 | 2.3% |
| CVX | 11.597 | $204.29 | 2.3% |
| COP | 17.760 | $132.37 | 2.3% |
| LLY | 1.756 | $1,314.47 | 2.3% |
| GILD | 14.552 | $155.66 | 2.2% |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, LQD 3.5%, MU 2.5%, AMD 2.5%, CRWD 2.5%, PANW 2.5%, TXN 2.5%, FTNT 2.5%, MRVL 2.5%, INTC 2.5%, COP 2.5%, CVX 2.5%, XOM 2.5%, GILD 2.5%, KO 2.5%, ADI 2.5%, AMGN 2.5%, MRK 2.5%, AMAT 2.5%, DE 2.5%, ASML 2.5%, ABBV 2.5%
