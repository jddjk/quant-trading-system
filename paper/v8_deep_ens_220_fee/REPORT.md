# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 10 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $101,166.99 (+1.17%)** | Cash $54.65

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.2% | 38.4% | 18.0% | 1.97 | 3.07 | -2.3% | 17.02 |
| SPY | 5.1% | 307.8% | 20.1% | 6.95 | 27.47 | -1.4% | 214.54 |
| QQQ | 5.0% | 290.6% | 27.5% | 5.04 | 20.82 | -1.6% | 176.48 |
| 60/40 | 2.7% | 110.2% | 11.2% | 6.51 | 24.54 | -1.0% | 114.14 |
| EW universe | 4.8% | 275.2% | 20.6% | 6.42 | 23.53 | -1.0% | 272.83 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 453.652 | $81.15 | 36.4% |
| DRN | 1314.832 | $10.30 | 13.4% |
| CURE | 72.252 | $152.83 | 10.9% |
| LULU | 55.250 | $97.86 | 5.3% |
| SBUX | 49.841 | $107.37 | 5.3% |
| DDOG | 25.965 | $202.44 | 5.2% |
| MELI | 3.518 | $1,465.02 | 5.1% |
| QBTS | 551.277 | $8.81 | 4.8% |
| NKE | 148.194 | $32.47 | 4.8% |
| ASTS | 170.950 | $25.19 | 4.3% |
| REGN | 3.672 | $1,038.25 | 3.8% |
| VRTX | 1.475 | $513.85 | 0.7% |

## Orders queued for next open

SHY 36.0%, DRN 13.1%, CURE 10.9%, LULU 5.0%, MELI 5.0%, SBUX 5.0%, DDOG 5.0%, NKE 5.0%, QBTS 4.8%, ASTS 4.3%, REGN 3.8%, VRTX 2.2%
