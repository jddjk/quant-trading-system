# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $102,205.77 (+2.21%)** | Cash $14,986.22

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.2% | 200.3% | 25.5% | 5.67 | 12.30 | -1.8% | 111.87 |
| SPY | 2.6% | 263.7% | 20.0% | 8.35 | 53.88 | -0.7% | 368.31 |
| QQQ | 3.6% | 502.0% | 33.0% | 6.62 | 22.50 | -1.5% | 330.40 |
| 60/40 | 0.8% | 46.8% | 14.0% | 5.28 | 77.37 | -0.8% | 56.87 |
| EW universe | 3.2% | 398.3% | 27.6% | 7.22 | 75.44 | -1.3% | 305.43 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $90.04 | 13.4% |
| TLT | 127.644 | $79.38 | 9.9% |
| SHY | 85.753 | $81.17 | 6.8% |
| LQD | 33.394 | $102.81 | 3.4% |
| AMD | 5.281 | $534.06 | 2.8% |
| ON | 39.044 | $71.06 | 2.7% |
| MU | 3.555 | $778.31 | 2.7% |
| LRCX | 12.107 | $225.92 | 2.7% |
| MRVL | 17.391 | $156.76 | 2.7% |
| TXN | 8.902 | $303.60 | 2.6% |
| AMAT | 7.287 | $370.50 | 2.6% |
| ADI | 6.775 | $397.97 | 2.6% |
| KLAC | 17.611 | $152.32 | 2.6% |
| FTNT | 20.894 | $127.22 | 2.6% |
| COP | 18.629 | $142.28 | 2.6% |
| INTC | 43.968 | $59.66 | 2.6% |
| CRWD | 11.371 | $229.87 | 2.6% |
| TSM | 6.536 | $398.73 | 2.5% |
| XOM | 15.261 | $170.59 | 2.5% |
| DDOG | 14.006 | $184.46 | 2.5% |
| ASML | 1.693 | $1,495.16 | 2.5% |
| PANW | 7.827 | $322.66 | 2.5% |
| CSCO | 26.178 | $95.64 | 2.4% |
| MRK | 16.850 | $147.76 | 2.4% |

## Orders queued for next open

MU 4.8%, MRVL 4.8%, INTC 4.8%, FTNT 4.8%, AMD 4.8%, AMAT 4.8%, TXN 4.8%, LRCX 4.8%, ADI 4.8%, COP 4.8%, MRK 4.8%, ASML 4.8%, XOM 4.8%, CSCO 4.8%, ON 4.8%, CVX 4.8%, TSM 4.8%, KLAC 4.8%, MCHP 4.8%, JNJ 4.8%, IEF 0.0%, TLT 0.0%, LQD 0.0%, SHY 0.0%
