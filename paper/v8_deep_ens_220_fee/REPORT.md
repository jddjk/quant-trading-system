# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 5 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $101,925.88 (+1.93%)** | Cash $191.29

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.9% | 232.6% | 20.9% | 6.12 | nan | -1.4% | 168.48 |
| SPY | 5.0% | 2084.5% | 24.9% | 12.47 | nan | -0.4% | 5484.84 |
| QQQ | 4.9% | 1957.5% | 38.9% | 8.06 | nan | -1.3% | 1508.13 |
| 60/40 | 2.7% | 437.9% | 13.4% | 12.62 | nan | -0.2% | 2022.47 |
| EW universe | 4.7% | 1712.9% | 28.1% | 10.54 | nan | -0.8% | 2043.49 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 442.206 | $81.07 | 35.2% |
| CURE | 108.954 | $148.01 | 15.8% |
| LABU | 34.876 | $227.30 | 7.8% |
| ASTS | 225.790 | $30.12 | 6.7% |
| MELI | 3.518 | $1,508.90 | 5.2% |
| SBUX | 49.841 | $104.72 | 5.1% |
| QBTS | 551.277 | $9.38 | 5.1% |
| DDOG | 25.965 | $196.45 | 5.0% |
| LULU | 55.250 | $91.71 | 5.0% |
| NKE | 148.194 | $32.62 | 4.7% |
| REGN | 3.672 | $1,032.19 | 3.7% |
| HON | 2.358 | $229.11 | 0.5% |

## Orders queued for next open

SHY 36.0%, DRN 13.4%, CURE 10.6%, MELI 5.0%, SBUX 5.0%, DDOG 5.0%, LULU 5.0%, QBTS 5.0%, ASTS 5.0%, NKE 5.0%, REGN 3.7%, VRTX 0.8%, HON 0.5%
