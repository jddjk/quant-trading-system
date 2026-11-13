# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `4158baa4526040b0`

**NAV: $103,607.13 (+3.61%)** | Cash $423.70

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.6% | 1862.1% | 26.8% | 13.87 | nan | -0.7% | 2491.08 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 171.506 | $81.31 | 13.5% |
| SNOW | 20.475 | $301.22 | 6.0% |
| PANW | 17.839 | $334.47 | 5.8% |
| MU | 7.111 | $811.30 | 5.6% |
| ON | 78.092 | $73.62 | 5.5% |
| ZS | 29.269 | $193.79 | 5.5% |
| FTNT | 41.790 | $128.10 | 5.2% |
| REGN | 5.421 | $959.41 | 5.0% |
| ETN | 14.368 | $360.62 | 5.0% |
| DDOG | 28.014 | $184.38 | 5.0% |
| DRN | 483.515 | $10.47 | 4.9% |
| CL | 51.416 | $98.00 | 4.9% |
| FAS | 27.623 | $181.49 | 4.8% |
| QBTS | 466.873 | $10.65 | 4.8% |
| MRK | 33.701 | $147.18 | 4.8% |
| CURE | 23.406 | $177.61 | 4.0% |
| CRWD | 12.488 | $229.06 | 2.8% |
| ADBE | 10.441 | $237.60 | 2.4% |
| LABU | 9.625 | $241.75 | 2.2% |
| LULU | 7.515 | $107.45 | 0.8% |
| AMGN | 1.607 | $468.11 | 0.7% |
| CSCO | 5.766 | $100.76 | 0.6% |

## Orders queued for next open

none
