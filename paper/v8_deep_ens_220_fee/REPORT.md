# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 7 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $103,501.39 (+3.50%)** | Cash $-32.04

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.5% | 324.4% | 16.6% | 8.75 | nan | -1.4% | 234.95 |
| SPY | 6.7% | 1411.0% | 19.7% | 13.53 | nan | -0.4% | 3712.59 |
| QQQ | 6.7% | 1450.2% | 30.4% | 9.06 | nan | -1.3% | 1117.26 |
| 60/40 | 3.7% | 358.2% | 10.5% | 13.88 | nan | -0.2% | 1654.21 |
| EW universe | 5.9% | 1024.5% | 22.3% | 10.79 | nan | -0.8% | 1222.25 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 453.652 | $81.13 | 35.6% |
| DRN | 1314.832 | $11.01 | 14.0% |
| CURE | 72.252 | $154.97 | 10.8% |
| MELI | 3.518 | $1,529.80 | 5.2% |
| SBUX | 49.841 | $106.66 | 5.1% |
| LULU | 55.250 | $96.18 | 5.1% |
| DDOG | 25.965 | $196.83 | 4.9% |
| QBTS | 551.277 | $9.18 | 4.9% |
| NKE | 148.194 | $33.29 | 4.8% |
| ASTS | 170.950 | $27.83 | 4.6% |
| REGN | 3.672 | $1,049.51 | 3.7% |
| VRTX | 1.475 | $525.41 | 0.7% |
| HON | 2.358 | $234.48 | 0.5% |

## Orders queued for next open

none
