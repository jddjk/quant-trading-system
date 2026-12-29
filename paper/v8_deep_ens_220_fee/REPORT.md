# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 8 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $103,122.78 (+3.12%)** | Cash $-32.04

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.1% | 202.5% | 16.2% | 6.96 | 9.92 | -1.4% | 146.70 |
| SPY | 6.4% | 846.0% | 19.6% | 11.35 | 106.63 | -0.4% | 2226.09 |
| QQQ | 6.4% | 834.1% | 29.1% | 7.78 | 20.43 | -1.3% | 642.65 |
| 60/40 | 3.5% | 250.3% | 10.6% | 11.53 | 104.60 | -0.2% | 1155.88 |
| EW universe | 5.8% | 651.9% | 21.6% | 9.34 | 25.51 | -0.9% | 759.85 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 453.652 | $81.12 | 35.7% |
| DRN | 1314.832 | $11.01 | 14.0% |
| CURE | 72.252 | $154.61 | 10.8% |
| LULU | 55.250 | $99.08 | 5.3% |
| SBUX | 49.841 | $107.89 | 5.2% |
| MELI | 3.518 | $1,515.59 | 5.2% |
| DDOG | 25.965 | $194.53 | 4.9% |
| NKE | 148.194 | $33.69 | 4.8% |
| QBTS | 551.277 | $8.72 | 4.7% |
| ASTS | 170.950 | $26.50 | 4.4% |
| REGN | 3.672 | $1,040.00 | 3.7% |
| VRTX | 1.475 | $522.51 | 0.7% |
| HON | 2.358 | $234.90 | 0.5% |

## Orders queued for next open

none
