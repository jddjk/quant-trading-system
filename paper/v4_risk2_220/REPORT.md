# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $100,909.49 (+0.91%)** | Cash $-765.32

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.9% | 57.8% | 27.3% | 2.98 | 4.18 | -2.2% | 26.74 |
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
| UPRO | 92.459 | $138.50 | 12.7% |
| DRN | 1225.750 | $10.31 | 12.5% |
| FAS | 66.936 | $181.54 | 12.0% |
| SHY | 147.005 | $81.17 | 11.8% |
| CURE | 61.632 | $177.38 | 10.8% |
| SNOW | 20.654 | $298.70 | 6.1% |
| ZS | 29.692 | $193.22 | 5.7% |
| REGN | 5.421 | $955.47 | 5.1% |
| DDOG | 28.013 | $184.46 | 5.1% |
| QBTS | 523.791 | $9.84 | 5.1% |
| CL | 51.414 | $99.67 | 5.1% |
| PANW | 15.298 | $322.66 | 4.9% |
| UNP | 12.392 | $302.44 | 3.7% |

## Orders queued for next open

none
