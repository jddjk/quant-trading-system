# Paper account: `macro_trend_tqqq_aggr`

Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 11 | **Fingerprint:** `7f6950a0d75e6a9b`

**NAV: $96,490.40 (-3.51%)** | Cash $-12.41

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.5% | -59.4% | 8.6% | -10.23 | -11.26 | -3.5% | -16.91 |
| SPY | 4.3% | 185.8% | 20.3% | 5.68 | 25.15 | -2.3% | 81.75 |
| QQQ | 3.9% | 160.4% | 27.2% | 3.96 | 18.32 | -2.7% | 59.62 |
| 60/40 | 1.8% | 54.9% | 12.2% | 4.43 | 15.16 | -1.9% | 29.32 |
| EW universe | 3.9% | 162.3% | 20.7% | 5.15 | 20.75 | -1.9% | 84.63 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 736.266 | $80.92 | 61.7% |
| TQQQ | 737.745 | $50.05 | 38.3% |

## Orders queued for next open

SHY 100.0%
