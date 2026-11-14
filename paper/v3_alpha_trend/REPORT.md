# Paper account: `v3_alpha_trend`

v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `6de7ade27af21b3a`

**NAV: $101,868.23 (+1.87%)** | Cash $-19.21

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.9% | 154.2% | 21.4% | 6.20 | 20.63 | -1.0% | 152.15 |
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
| SNOW | 20.654 | $298.70 | 6.1% |
| COP | 42.535 | $142.28 | 5.9% |
| UNP | 19.797 | $302.44 | 5.9% |
| PANW | 17.899 | $322.66 | 5.7% |
| ZS | 29.692 | $193.22 | 5.6% |
| ADBE | 22.978 | $243.08 | 5.5% |
| ON | 78.088 | $71.06 | 5.4% |
| LULU | 50.671 | $105.65 | 5.3% |
| LMT | 8.733 | $596.04 | 5.1% |
| REGN | 5.421 | $955.47 | 5.1% |
| DDOG | 28.013 | $184.46 | 5.1% |
| QBTS | 523.791 | $9.84 | 5.1% |
| JNJ | 17.986 | $285.75 | 5.0% |
| CL | 51.414 | $99.67 | 5.0% |
| TMO | 7.151 | $700.22 | 4.9% |
| MRK | 33.700 | $147.76 | 4.9% |
| META | 7.923 | $623.61 | 4.9% |
| MU | 6.206 | $778.31 | 4.7% |
| NEE | 51.866 | $85.12 | 4.3% |
| ETN | 1.520 | $352.97 | 0.5% |

## Orders queued for next open

MRK 6.2%, LULU 5.7%, ADBE 5.3%, REGN 5.0%, CL 5.0%, FTNT 5.0%, COP 5.0%, LMT 5.0%, ETN 5.0%, MDLZ 5.0%, TMO 5.0%, JNJ 5.0%, UNP 5.0%, HON 5.0%, PFE 5.0%, GE 5.0%, ON 4.4%, NEE 4.3%, BLK 4.1%, MU 3.1%, AMGN 1.6%, IBM 0.3%
