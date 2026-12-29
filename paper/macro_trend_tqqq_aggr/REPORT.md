# Paper account: `macro_trend_tqqq_aggr`

Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 8 | **Fingerprint:** `7f6950a0d75e6a9b`

**NAV: $99,559.12 (-0.44%)** | Cash $-12.41

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -14.7% | 3.7% | -3.03 | -3.48 | -0.5% | -32.47 |
| SPY | 6.4% | 846.0% | 19.6% | 11.35 | 106.63 | -0.4% | 2226.09 |
| QQQ | 6.4% | 834.1% | 29.1% | 7.78 | 20.43 | -1.3% | 642.65 |
| 60/40 | 3.5% | 250.3% | 10.6% | 11.53 | 104.60 | -0.2% | 1155.88 |
| EW universe | 5.8% | 651.9% | 21.6% | 9.34 | 25.51 | -0.9% | 759.85 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 736.266 | $81.12 | 60.0% |
| TQQQ | 737.745 | $54.01 | 40.0% |

## Orders queued for next open

none
