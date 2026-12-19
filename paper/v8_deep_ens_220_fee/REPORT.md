# Paper account: `v8_deep_ens_220_fee`

v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 3 | **Fingerprint:** `cad7e693ee96bcab`

**NAV: $102,008.28 (+2.01%)** | Cash $191.29

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.0% | 1124.8% | 11.0% | 32.90 | nan | 0.0% | nan |
| SPY | 4.5% | 25142.1% | 24.2% | 27.39 | nan | 0.0% | nan |
| QQQ | 6.1% | 173241.2% | 32.3% | 26.63 | nan | 0.0% | nan |
| 60/40 | 2.3% | 1713.4% | 12.4% | 32.31 | nan | 0.0% | nan |
| EW universe | 5.1% | 53905.1% | 16.8% | 45.63 | nan | 0.0% | nan |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Model trained through: 2026-11-09

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 442.206 | $81.11 | 35.2% |
| CURE | 108.954 | $145.20 | 15.5% |
| LABU | 34.876 | $240.23 | 8.2% |
| ASTS | 225.790 | $28.12 | 6.2% |
| QBTS | 551.277 | $10.42 | 5.6% |
| DDOG | 25.965 | $203.12 | 5.2% |
| SBUX | 49.841 | $104.88 | 5.1% |
| MELI | 3.518 | $1,456.64 | 5.0% |
| LULU | 55.250 | $90.66 | 4.9% |
| NKE | 148.194 | $31.75 | 4.6% |
| REGN | 3.672 | $1,029.90 | 3.7% |
| HON | 2.358 | $227.50 | 0.5% |

## Orders queued for next open

none
