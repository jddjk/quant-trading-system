# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `173012092387b825`

**NAV: $102,113.94 (+2.11%)** | Cash $0.98

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.1% | 1295.4% | 34.3% | 10.14 | nan | -0.5% | 2781.98 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| DRN | 1450.545 | $10.49 | 14.9% |
| FAS | 82.869 | $178.50 | 14.5% |
| CURE | 70.218 | $177.61 | 12.2% |
| SHY | 147.005 | $81.32 | 11.7% |
| LABU | 28.874 | $236.32 | 6.7% |
| SNOW | 20.474 | $295.76 | 5.9% |
| PANW | 17.839 | $326.36 | 5.7% |
| ON | 78.088 | $69.61 | 5.3% |
| FTNT | 41.789 | $123.57 | 5.1% |
| DDOG | 28.013 | $178.40 | 4.9% |
| REGN | 5.421 | $916.06 | 4.9% |
| QBTS | 466.853 | $10.48 | 4.8% |
| ZS | 13.827 | $194.92 | 2.6% |
| CL | 8.434 | $98.09 | 0.8% |

## Orders queued for next open

none
