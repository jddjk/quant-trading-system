# Paper account: `macro_trend_tqqq_aggr`

Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 10 | **Fingerprint:** `7f6950a0d75e6a9b`

**NAV: $97,965.55 (-2.03%)** | Cash $-12.41

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.0% | -43.8% | 6.1% | -8.64 | -9.53 | -2.0% | -21.51 |
| SPY | 5.1% | 307.8% | 20.1% | 6.95 | 27.47 | -1.4% | 214.54 |
| QQQ | 5.0% | 290.6% | 27.5% | 5.04 | 20.82 | -1.6% | 176.48 |
| 60/40 | 2.7% | 110.2% | 11.2% | 6.51 | 24.54 | -1.0% | 114.14 |
| EW universe | 4.8% | 275.2% | 20.6% | 6.42 | 23.53 | -1.0% | 272.83 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 736.266 | $81.15 | 61.0% |
| TQQQ | 737.745 | $51.82 | 39.0% |

## Orders queued for next open

none
