# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 5 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $97,290.94 (-2.71%)** | Cash $4,980.28

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.7% | -82.3% | 52.3% | -2.51 | -3.55 | -6.0% | -13.62 |
| SPY | 0.2% | 15.1% | 13.3% | 3.82 | 15.94 | -0.7% | 21.06 |
| QQQ | 0.1% | 5.1% | 24.9% | 1.64 | 4.20 | -1.5% | 3.38 |
| 60/40 | -0.6% | -33.0% | 9.9% | -0.84 | -8.37 | -0.8% | -40.00 |
| EW universe | -0.0% | -2.5% | 17.0% | 1.93 | 12.17 | -1.3% | -1.89 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| ZS | 32.575 | $193.22 | 6.5% |
| MU | 6.969 | $778.31 | 5.6% |
| AMD | 9.944 | $534.06 | 5.5% |
| ON | 74.184 | $71.06 | 5.4% |
| REGN | 5.462 | $955.47 | 5.4% |
| DDOG | 28.260 | $184.46 | 5.4% |
| FTNT | 40.816 | $127.22 | 5.3% |
| SNOW | 17.219 | $298.70 | 5.3% |
| CRWD | 22.250 | $229.87 | 5.3% |
| KLAC | 33.577 | $152.32 | 5.3% |
| CL | 50.803 | $99.67 | 5.2% |
| NOW | 49.727 | $100.66 | 5.1% |
| PANW | 15.401 | $322.66 | 5.1% |
| MELI | 3.307 | $1,491.49 | 5.1% |
| TMO | 6.930 | $700.22 | 5.0% |
| ISRG | 10.858 | $443.59 | 5.0% |
| CSCO | 39.051 | $95.64 | 3.8% |
| MRVL | 18.097 | $156.76 | 2.9% |
| PLTR | 16.325 | $171.58 | 2.9% |

## Orders queued for next open

none
