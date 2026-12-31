# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 9 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $102,894.21 (+2.89%)** | Cash $54.65

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.9% | 145.6% | 15.4% | 5.98 | 9.25 | -1.4% | 105.50 |
| SPY | 6.1% | 547.2% | 19.4% | 9.61 | 125.69 | -0.5% | 1022.93 |
| QQQ | 5.8% | 487.8% | 28.2% | 6.42 | 22.21 | -1.3% | 375.85 |
| 60/40 | 3.3% | 174.0% | 10.7% | 9.30 | 90.55 | -0.4% | 411.40 |
| EW universe | 5.6% | 451.8% | 20.1% | 8.53 | 29.52 | -0.8% | 573.22 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 453.652 | $81.11 | 35.8% |
| DRN | 1314.832 | $10.73 | 13.7% |
| CURE | 72.252 | $155.45 | 10.9% |
| LULU | 55.250 | $97.78 | 5.3% |
| SBUX | 49.841 | $107.82 | 5.2% |
| MELI | 3.518 | $1,493.68 | 5.1% |
| DDOG | 25.965 | $195.04 | 4.9% |
| QBTS | 551.277 | $8.99 | 4.8% |
| NKE | 148.194 | $33.42 | 4.8% |
| ASTS | 170.950 | $26.47 | 4.4% |
| REGN | 3.672 | $1,048.05 | 3.7% |
| VRTX | 1.475 | $522.24 | 0.7% |
| HON | 2.358 | $236.18 | 0.5% |

## Orders queued for next open

none
