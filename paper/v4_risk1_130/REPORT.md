# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,174.13 (+1.17%)** | Cash $-716.34

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.2% | 80.1% | 21.5% | 4.45 | 10.34 | -1.3% | 59.66 |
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
| SHY | 148.770 | $81.17 | 11.9% |
| SSO | 96.547 | $67.05 | 6.4% |
| SNOW | 20.654 | $298.70 | 6.1% |
| ZS | 29.692 | $193.22 | 5.7% |
| REGN | 5.421 | $955.47 | 5.1% |
| DDOG | 28.013 | $184.46 | 5.1% |
| QBTS | 523.791 | $9.84 | 5.1% |
| CL | 51.414 | $99.67 | 5.1% |
| META | 8.124 | $623.61 | 5.0% |
| UNP | 16.630 | $302.44 | 5.0% |
| MRK | 33.700 | $147.76 | 4.9% |
| PANW | 15.359 | $322.66 | 4.9% |
| FTNT | 38.777 | $127.22 | 4.9% |
| LULU | 44.667 | $105.65 | 4.7% |
| DRN | 410.323 | $10.31 | 4.2% |
| CURE | 23.406 | $177.38 | 4.1% |
| FAS | 22.407 | $181.54 | 4.0% |
| ETN | 10.143 | $352.97 | 3.5% |
| COP | 20.614 | $142.28 | 2.9% |
| LMT | 3.526 | $596.04 | 2.1% |
| ON | 0.872 | $71.06 | 0.1% |

## Orders queued for next open

none
