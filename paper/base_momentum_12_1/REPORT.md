# Paper account: `base_momentum_12_1`

Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `a845d27e9e52c6af`

**NAV: $100,594.20 (+0.59%)** | Cash $5,097.81

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.6% | 4.1% | 22.1% | 0.35 | 0.57 | -7.7% | 0.53 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| XOM | 29.837 | $163.73 | 4.9% |
| CVX | 22.613 | $215.87 | 4.9% |
| FTNT | 22.829 | $213.67 | 4.8% |
| COP | 34.913 | $139.42 | 4.8% |
| MRK | 35.097 | $137.39 | 4.8% |
| PANW | 9.372 | $514.17 | 4.8% |
| CRWD | 17.851 | $269.57 | 4.8% |
| JNJ | 18.673 | $257.09 | 4.8% |
| GILD | 29.209 | $163.84 | 4.8% |
| AMGN | 10.165 | $470.33 | 4.8% |
| ABBV | 16.440 | $290.78 | 4.8% |
| KO | 51.249 | $93.24 | 4.8% |
| AAPL | 14.157 | $337.33 | 4.7% |
| SBUX | 45.159 | $105.71 | 4.7% |
| AMD | 10.101 | $466.37 | 4.7% |
| DE | 7.648 | $615.51 | 4.7% |
| MRVL | 30.247 | $155.54 | 4.7% |
| TXN | 16.489 | $283.62 | 4.6% |
| INTC | 83.862 | $55.52 | 4.6% |
| MU | 6.765 | $680.03 | 4.6% |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, LQD 3.5%, MU 2.5%, AMD 2.5%, PANW 2.5%, CRWD 2.5%, FTNT 2.5%, MRVL 2.5%, TXN 2.5%, INTC 2.5%, COP 2.5%, AMGN 2.5%, CVX 2.5%, GILD 2.5%, DE 2.5%, XOM 2.5%, KO 2.5%, MRK 2.5%, ADI 2.5%, SNOW 2.5%, DDOG 2.5%, CSCO 2.5%
