# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $102,911.11 (+2.91%)** | Cash $-19.20

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.9% | 1013.9% | 22.9% | 13.64 | nan | -0.7% | 1549.52 |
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
| SNOW | 20.654 | $301.22 | 6.0% |
| PANW | 17.899 | $334.47 | 5.8% |
| UNP | 19.797 | $302.11 | 5.8% |
| COP | 42.535 | $137.86 | 5.7% |
| ZS | 29.692 | $193.79 | 5.6% |
| ON | 78.088 | $73.62 | 5.6% |
| QBTS | 523.791 | $10.65 | 5.4% |
| ADBE | 22.978 | $237.60 | 5.3% |
| LULU | 50.671 | $107.45 | 5.3% |
| LMT | 8.733 | $610.05 | 5.2% |
| REGN | 5.421 | $959.41 | 5.1% |
| DDOG | 28.013 | $184.38 | 5.0% |
| TMO | 7.151 | $717.71 | 5.0% |
| JNJ | 17.986 | $280.41 | 4.9% |
| CL | 51.414 | $98.00 | 4.9% |
| MU | 6.206 | $811.30 | 4.9% |
| META | 7.923 | $628.77 | 4.8% |
| MRK | 33.700 | $147.18 | 4.8% |
| NEE | 51.866 | $85.99 | 4.3% |
| ETN | 1.520 | $360.62 | 0.5% |

## Orders queued for next open

none
