# Paper account: `macro_trend_tqqq_aggr`

Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 6 | **Fingerprint:** `7f6950a0d75e6a9b`

**NAV: $99,583.88 (-0.42%)** | Cash $-10.76

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -19.0% | 2.1% | -4.42 | -3.12 | -0.5% | -41.85 |
| SPY | 5.8% | 1650.7% | 21.8% | 13.08 | nan | -0.4% | 4343.52 |
| QQQ | 6.2% | 1956.1% | 33.7% | 9.18 | nan | -1.3% | 1507.09 |
| 60/40 | 3.2% | 388.9% | 11.7% | 13.40 | nan | -0.2% | 1795.78 |
| EW universe | 5.3% | 1262.7% | 24.7% | 10.71 | nan | -0.8% | 1506.34 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 1228.350 | $81.08 | 100.0% |

## Orders queued for next open

SHY 59.9%, TQQQ 40.1%
