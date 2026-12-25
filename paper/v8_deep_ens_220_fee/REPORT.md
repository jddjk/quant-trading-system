# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 6 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $102,431.78 (+2.43%)** | Cash $-32.04

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.4% | 235.7% | 18.1% | 6.93 | nan | -1.4% | 170.71 |
| SPY | 5.8% | 1650.7% | 21.8% | 13.08 | nan | -0.4% | 4343.52 |
| QQQ | 6.2% | 1956.1% | 33.7% | 9.18 | nan | -1.3% | 1507.09 |
| 60/40 | 3.2% | 388.9% | 11.7% | 13.40 | nan | -0.2% | 1795.78 |
| EW universe | 5.3% | 1262.7% | 24.7% | 10.71 | nan | -0.8% | 1506.34 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 453.652 | $81.08 | 35.9% |
| DRN | 1314.832 | $10.63 | 13.6% |
| CURE | 72.252 | $150.95 | 10.6% |
| MELI | 3.518 | $1,517.36 | 5.2% |
| LULU | 55.250 | $95.47 | 5.1% |
| SBUX | 49.841 | $105.40 | 5.1% |
| DDOG | 25.965 | $195.20 | 4.9% |
| QBTS | 551.277 | $8.97 | 4.8% |
| NKE | 148.194 | $33.01 | 4.8% |
| ASTS | 170.950 | $28.56 | 4.8% |
| REGN | 3.672 | $1,043.34 | 3.7% |
| VRTX | 1.475 | $522.31 | 0.8% |
| HON | 2.358 | $231.82 | 0.5% |

## Orders queued for next open

none
