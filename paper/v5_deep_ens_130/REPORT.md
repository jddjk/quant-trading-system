# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `4158baa4526040b0`

**NAV: $101,882.71 (+1.88%)** | Cash $-785.54

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.9% | 156.0% | 26.3% | 5.01 | 23.98 | -1.7% | 93.74 |
| SPY | 2.6% | 263.7% | 20.0% | 8.35 | 53.88 | -0.7% | 368.31 |
| QQQ | 3.6% | 502.0% | 33.0% | 6.62 | 22.50 | -1.5% | 330.40 |
| 60/40 | 0.8% | 46.8% | 14.0% | 5.28 | 77.37 | -0.8% | 56.87 |
| EW universe | 3.2% | 398.3% | 27.6% | 7.22 | 75.44 | -1.3% | 305.43 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 150.384 | $81.17 | 12.0% |
| SSO | 97.595 | $67.05 | 6.4% |
| FTNT | 41.790 | $127.22 | 5.2% |
| REGN | 5.421 | $955.47 | 5.1% |
| DDOG | 28.014 | $184.46 | 5.1% |
| MCHP | 83.290 | $61.68 | 5.0% |
| AMGN | 11.017 | $465.67 | 5.0% |
| CL | 51.416 | $99.67 | 5.0% |
| SNOW | 17.077 | $298.70 | 5.0% |
| ETN | 14.368 | $352.97 | 5.0% |
| PANW | 15.526 | $322.66 | 4.9% |
| ON | 70.229 | $71.06 | 4.9% |
| MRK | 33.701 | $147.76 | 4.9% |
| DRN | 414.776 | $10.31 | 4.2% |
| CSCO | 44.087 | $95.64 | 4.1% |
| CURE | 23.406 | $177.38 | 4.1% |
| FAS | 22.650 | $181.54 | 4.0% |
| TMO | 4.964 | $700.22 | 3.4% |
| ZS | 15.933 | $193.22 | 3.0% |
| CRWD | 12.488 | $229.87 | 2.8% |
| SHOP | 10.412 | $146.78 | 1.5% |

## Orders queued for next open

none
