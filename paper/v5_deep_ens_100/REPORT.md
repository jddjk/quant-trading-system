# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $102,127.26 (+2.13%)** | Cash $-5.12

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.1% | 188.9% | 26.7% | 5.38 | 50.43 | -1.6% | 118.58 |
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
| SNOW | 20.474 | $298.70 | 6.0% |
| PANW | 17.839 | $322.66 | 5.6% |
| ZS | 29.268 | $193.22 | 5.5% |
| ON | 78.088 | $71.06 | 5.4% |
| MU | 7.111 | $778.31 | 5.4% |
| ADBE | 22.588 | $243.08 | 5.4% |
| CRWD | 23.866 | $229.87 | 5.4% |
| FTNT | 41.789 | $127.22 | 5.2% |
| LMT | 8.733 | $596.04 | 5.1% |
| LULU | 49.067 | $105.65 | 5.1% |
| REGN | 5.421 | $955.47 | 5.1% |
| DDOG | 28.013 | $184.46 | 5.1% |
| CL | 51.414 | $99.67 | 5.0% |
| ETN | 14.368 | $352.97 | 5.0% |
| CSCO | 52.356 | $95.64 | 4.9% |
| TMO | 7.151 | $700.22 | 4.9% |
| AMGN | 10.749 | $465.67 | 4.9% |
| MRK | 33.700 | $147.76 | 4.9% |
| QBTS | 466.853 | $9.84 | 4.5% |
| META | 2.733 | $623.61 | 1.7% |

## Orders queued for next open

MRK 6.0%, LULU 5.6%, CL 5.0%, REGN 5.0%, FTNT 5.0%, ETN 5.0%, TMO 5.0%, ON 5.0%, CSCO 5.0%, MDLZ 5.0%, GILD 5.0%, MCHP 5.0%, LMT 5.0%, ADBE 5.0%, UNP 5.0%, HON 4.9%, AMGN 4.9%, JNJ 4.0%, COP 3.7%, MU 3.6%, BLK 2.4%
