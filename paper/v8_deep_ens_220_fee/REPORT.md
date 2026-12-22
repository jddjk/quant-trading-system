# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 4 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $103,352.71 (+3.35%)** | Cash $191.29

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.4% | 1496.0% | 8.3% | 30.54 | nan | 0.0% | nan |
| SPY | 5.4% | 8308.3% | 22.1% | 20.17 | nan | 0.0% | nan |
| QQQ | 6.3% | 16793.4% | 34.5% | 15.21 | nan | 0.0% | nan |
| 60/40 | 2.9% | 1030.8% | 11.6% | 21.05 | nan | 0.0% | nan |
| EW universe | 5.6% | 9559.1% | 22.5% | 20.64 | nan | 0.0% | nan |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 442.206 | $81.05 | 34.7% |
| CURE | 108.954 | $147.00 | 15.5% |
| LABU | 34.876 | $238.66 | 8.1% |
| ASTS | 225.790 | $32.83 | 7.2% |
| QBTS | 551.277 | $10.49 | 5.6% |
| DDOG | 25.965 | $204.14 | 5.1% |
| MELI | 3.518 | $1,488.75 | 5.1% |
| SBUX | 49.841 | $103.44 | 5.0% |
| LULU | 55.250 | $89.94 | 4.8% |
| NKE | 148.194 | $32.39 | 4.6% |
| REGN | 3.672 | $1,029.86 | 3.7% |
| HON | 2.358 | $229.60 | 0.5% |

## Orders queued for next open

none
