# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 3 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $104,651.59 (+4.65%)** | Cash $3,730.17

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 4.7% | 30659.2% | 37.8% | 18.31 | nan | 0.0% | nan |
| SPY | 0.9% | 227.5% | 18.9% | 10.62 | nan | -0.4% | 618.15 |
| QQQ | 1.6% | 660.9% | 33.6% | 8.33 | nan | -0.7% | 978.17 |
| 60/40 | 0.2% | 27.5% | 14.9% | 6.01 | nan | -0.6% | 48.62 |
| EW universe | 1.3% | 389.9% | 20.4% | 12.10 | nan | -0.3% | 1430.84 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| TQQQ | 446.668 | $60.44 | 25.8% |
| ZS | 24.431 | $193.79 | 4.5% |
| MU | 5.227 | $811.30 | 4.1% |
| AMD | 7.458 | $552.90 | 3.9% |
| ON | 55.638 | $73.62 | 3.9% |
| KLAC | 25.183 | $161.01 | 3.9% |
| REGN | 4.097 | $959.41 | 3.8% |
| FTNT | 30.612 | $128.10 | 3.7% |
| DDOG | 21.195 | $184.38 | 3.7% |
| SNOW | 12.914 | $301.22 | 3.7% |
| PANW | 11.551 | $334.47 | 3.7% |
| NOW | 37.295 | $102.76 | 3.7% |
| CRWD | 16.687 | $229.06 | 3.7% |
| MELI | 2.480 | $1,512.02 | 3.6% |
| CL | 38.102 | $98.00 | 3.6% |
| TMO | 5.198 | $717.71 | 3.6% |
| ISRG | 8.144 | $449.53 | 3.5% |
| DE | 4.739 | $691.75 | 3.1% |
| CSCO | 29.288 | $100.76 | 2.8% |
| MRVL | 13.573 | $168.80 | 2.2% |
| PLTR | 12.244 | $172.40 | 2.0% |

## Orders queued for next open

none
