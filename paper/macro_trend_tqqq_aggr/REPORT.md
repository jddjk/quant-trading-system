# Paper account: `macro_trend_tqqq_aggr`

Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 7 | **Fingerprint:** `7f6950a0d75e6a9b`

**NAV: $99,920.60 (-0.08%)** | Cash $-12.41

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.1% | -3.3% | 3.3% | 0.66 | 0.56 | -0.5% | -7.24 |
| SPY | 6.7% | 1411.0% | 19.7% | 13.53 | nan | -0.4% | 3712.59 |
| QQQ | 6.7% | 1450.2% | 30.4% | 9.06 | nan | -1.3% | 1117.26 |
| 60/40 | 3.7% | 358.2% | 10.5% | 13.88 | nan | -0.2% | 1654.21 |
| EW universe | 5.9% | 1024.5% | 22.3% | 10.79 | nan | -0.8% | 1222.25 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 736.266 | $81.13 | 59.8% |
| TQQQ | 737.745 | $54.49 | 40.2% |

## Orders queued for next open

none
