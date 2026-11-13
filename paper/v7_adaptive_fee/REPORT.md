# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 3 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $103,546.70 (+3.55%)** | Cash $4,980.28

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 3.5% | 7975.5% | 28.5% | 19.58 | nan | 0.0% | nan |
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
| ZS | 32.575 | $193.79 | 6.1% |
| MU | 6.969 | $811.30 | 5.5% |
| AMD | 9.944 | $552.90 | 5.3% |
| ON | 74.184 | $73.62 | 5.3% |
| KLAC | 33.577 | $161.01 | 5.2% |
| REGN | 5.462 | $959.41 | 5.1% |
| FTNT | 40.816 | $128.10 | 5.0% |
| DDOG | 28.260 | $184.38 | 5.0% |
| SNOW | 17.219 | $301.22 | 5.0% |
| PANW | 15.401 | $334.47 | 5.0% |
| NOW | 49.727 | $102.76 | 4.9% |
| CRWD | 22.250 | $229.06 | 4.9% |
| MELI | 3.307 | $1,512.02 | 4.8% |
| CL | 50.803 | $98.00 | 4.8% |
| TMO | 6.930 | $717.71 | 4.8% |
| ISRG | 10.858 | $449.53 | 4.7% |
| DE | 6.319 | $691.75 | 4.2% |
| CSCO | 39.051 | $100.76 | 3.8% |
| MRVL | 18.097 | $168.80 | 3.0% |
| PLTR | 16.325 | $172.40 | 2.7% |

## Orders queued for next open

none
