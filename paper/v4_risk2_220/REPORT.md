# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $102,891.48 (+2.89%)** | Cash $-37.89

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.9% | 996.1% | 23.8% | 12.86 | nan | -0.6% | 1549.59 |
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
| DRN | 1450.545 | $10.47 | 14.8% |
| FAS | 82.869 | $181.49 | 14.6% |
| CURE | 70.218 | $177.61 | 12.1% |
| SHY | 147.005 | $81.31 | 11.6% |
| LABU | 28.874 | $241.75 | 6.8% |
| SNOW | 20.654 | $301.22 | 6.0% |
| PANW | 17.361 | $334.47 | 5.6% |
| ZS | 29.692 | $193.79 | 5.6% |
| QBTS | 523.791 | $10.65 | 5.4% |
| REGN | 5.421 | $959.41 | 5.1% |
| DDOG | 28.013 | $184.38 | 5.0% |
| CL | 51.414 | $98.00 | 4.9% |
| ON | 34.399 | $73.62 | 2.5% |

## Orders queued for next open

none
