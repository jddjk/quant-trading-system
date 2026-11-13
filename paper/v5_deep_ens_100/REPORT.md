# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $103,780.40 (+3.78%)** | Cash $-5.12

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.8% | 2157.8% | 28.0% | 13.78 | nan | -0.8% | 2845.91 |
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
| SNOW | 20.474 | $301.22 | 5.9% |
| PANW | 17.839 | $334.47 | 5.7% |
| MU | 7.111 | $811.30 | 5.6% |
| ON | 78.088 | $73.62 | 5.5% |
| ZS | 29.268 | $193.79 | 5.5% |
| CRWD | 23.866 | $229.06 | 5.3% |
| ADBE | 22.588 | $237.60 | 5.2% |
| FTNT | 41.789 | $128.10 | 5.2% |
| LMT | 8.733 | $610.05 | 5.1% |
| CSCO | 52.356 | $100.76 | 5.1% |
| LULU | 49.067 | $107.45 | 5.1% |
| REGN | 5.421 | $959.41 | 5.0% |
| ETN | 14.368 | $360.62 | 5.0% |
| DDOG | 28.013 | $184.38 | 5.0% |
| TMO | 7.151 | $717.71 | 4.9% |
| CL | 51.414 | $98.00 | 4.9% |
| AMGN | 10.749 | $468.11 | 4.8% |
| QBTS | 466.853 | $10.65 | 4.8% |
| MRK | 33.700 | $147.18 | 4.8% |
| META | 2.733 | $628.77 | 1.7% |

## Orders queued for next open

none
