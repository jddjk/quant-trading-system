# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $101,436.62 (+1.44%)** | Cash $-19.20

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.4% | 503.3% | 31.0% | 8.29 | nan | -0.7% | 769.23 |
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
| SNOW | 20.654 | $295.76 | 6.0% |
| UNP | 19.797 | $300.62 | 5.9% |
| PANW | 17.899 | $326.36 | 5.8% |
| ZS | 29.692 | $194.92 | 5.7% |
| COP | 42.535 | $135.59 | 5.7% |
| LULU | 50.671 | $110.37 | 5.5% |
| QBTS | 523.791 | $10.48 | 5.4% |
| ADBE | 22.978 | $236.70 | 5.4% |
| ON | 78.088 | $69.61 | 5.4% |
| LMT | 8.733 | $603.12 | 5.2% |
| TMO | 7.151 | $718.20 | 5.1% |
| META | 7.923 | $641.39 | 5.0% |
| JNJ | 17.986 | $280.78 | 5.0% |
| CL | 51.414 | $98.09 | 5.0% |
| DDOG | 28.013 | $178.40 | 4.9% |
| MRK | 33.700 | $148.05 | 4.9% |
| REGN | 5.421 | $916.06 | 4.9% |
| MU | 6.206 | $725.11 | 4.4% |
| NEE | 51.866 | $86.27 | 4.4% |
| ETN | 1.520 | $354.22 | 0.5% |

## Orders queued for next open

none
