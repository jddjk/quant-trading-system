# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 11 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $100,515.12 (+0.52%)** | Cash $-915.17

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.5% | 13.8% | 17.0% | 1.40 | 2.91 | -2.9% | 4.79 |
| SPY | 4.3% | 185.8% | 20.3% | 5.68 | 25.15 | -2.3% | 81.75 |
| QQQ | 3.9% | 160.4% | 27.2% | 3.96 | 18.32 | -2.7% | 59.62 |
| 60/40 | 1.8% | 54.9% | 12.2% | 4.43 | 15.16 | -1.9% | 29.32 |
| EW universe | 3.9% | 162.3% | 20.7% | 5.15 | 20.75 | -1.9% | 84.63 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 453.652 | $80.92 | 36.5% |
| DRN | 1314.832 | $9.88 | 12.9% |
| CURE | 72.252 | $150.27 | 10.8% |
| LULU | 55.250 | $98.66 | 5.4% |
| SBUX | 49.841 | $105.71 | 5.2% |
| DDOG | 25.965 | $200.73 | 5.2% |
| MELI | 3.518 | $1,478.85 | 5.2% |
| NKE | 148.194 | $32.44 | 4.8% |
| QBTS | 551.277 | $8.45 | 4.6% |
| ASTS | 170.950 | $24.83 | 4.2% |
| REGN | 3.672 | $1,026.73 | 3.8% |
| PFE | 36.604 | $26.41 | 1.0% |
| VRTX | 1.475 | $512.51 | 0.8% |
| HON | 2.358 | $227.27 | 0.5% |

## Orders queued for next open

SHY 48.0%, CURE 12.0%, SBUX 5.0%, MELI 5.0%, LULU 5.0%, DDOG 5.0%, NKE 5.0%, QBTS 4.6%, ASTS 4.2%, REGN 3.8%, PFE 1.0%, VRTX 0.8%, HON 0.7%
