# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $101,672.36 (+1.67%)** | Cash $-37.89

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 708.3% | 33.4% | 8.62 | nan | -0.6% | 1101.79 |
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
| DRN | 1450.545 | $10.49 | 15.0% |
| FAS | 82.869 | $178.50 | 14.5% |
| CURE | 70.218 | $177.61 | 12.3% |
| SHY | 147.005 | $81.32 | 11.8% |
| LABU | 28.874 | $236.32 | 6.7% |
| SNOW | 20.654 | $295.76 | 6.0% |
| ZS | 29.692 | $194.92 | 5.7% |
| PANW | 17.361 | $326.36 | 5.6% |
| QBTS | 523.791 | $10.48 | 5.4% |
| CL | 51.414 | $98.09 | 5.0% |
| DDOG | 28.013 | $178.40 | 4.9% |
| REGN | 5.421 | $916.06 | 4.9% |
| ON | 34.399 | $69.61 | 2.4% |

## Orders queued for next open

none
