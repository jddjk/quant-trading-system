# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

<<<<<<< HEAD
**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 1 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $100,000.00 (+0.00%)** | Cash $100,000.00
=======
**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 5 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $98,726.97 (-1.27%)** | Cash $3,730.17
>>>>>>> ea19594abf06cbacb8841d85ffcfd04e7c3b6841

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

<<<<<<< HEAD
_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.9, VIX/VIX3M 0.96, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.97, shift (Mahalanobis^2) 11.5
=======
| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -1.3% | -55.4% | 53.6% | -0.70 | -2.05 | -5.7% | -9.78 |
| SPY | 0.2% | 15.1% | 13.3% | 3.82 | 15.94 | -0.7% | 21.06 |
| QQQ | 0.1% | 5.1% | 24.9% | 1.64 | 4.20 | -1.5% | 3.38 |
| 60/40 | -0.6% | -33.0% | 9.9% | -0.84 | -8.37 | -0.8% | -40.00 |
| EW universe | -0.0% | -2.5% | 17.0% | 1.93 | 12.17 | -1.3% | -1.89 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
>>>>>>> ea19594abf06cbacb8841d85ffcfd04e7c3b6841
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
<<<<<<< HEAD
| (cash only) | | | |

## Orders queued for next open

TQQQ 25.0%, CRWD 4.9%, ZS 4.8%, PANW 3.8%, DDOG 3.8%, FTNT 3.8%, SNOW 3.8%, REGN 3.8%, ON 3.8%, TMO 3.8%, CL 3.8%, SHOP 3.8%, DUK 3.8%, AXP 3.8%, ISRG 3.8%, KLAC 3.8%, DE 3.8%, MU 3.8%, AMD 3.8%, MELI 2.8%, GE 2.1%, CSCO 0.5%
=======
| TQQQ | 446.668 | $57.68 | 26.1% |
| ZS | 24.431 | $193.22 | 4.8% |
| MU | 5.227 | $778.31 | 4.1% |
| AMD | 7.458 | $534.06 | 4.0% |
| ON | 55.638 | $71.06 | 4.0% |
| REGN | 4.097 | $955.47 | 4.0% |
| DDOG | 21.195 | $184.46 | 4.0% |
| FTNT | 30.612 | $127.22 | 3.9% |
| SNOW | 12.914 | $298.70 | 3.9% |
| CRWD | 16.687 | $229.87 | 3.9% |
| KLAC | 25.183 | $152.32 | 3.9% |
| CL | 38.102 | $99.67 | 3.8% |
| NOW | 37.295 | $100.66 | 3.8% |
| PANW | 11.551 | $322.66 | 3.8% |
| MELI | 2.480 | $1,491.49 | 3.7% |
| TMO | 5.198 | $700.22 | 3.7% |
| ISRG | 8.144 | $443.59 | 3.7% |
| CSCO | 29.288 | $95.64 | 2.8% |
| MRVL | 13.573 | $156.76 | 2.2% |
| PLTR | 12.244 | $171.58 | 2.1% |

## Orders queued for next open

none
>>>>>>> ea19594abf06cbacb8841d85ffcfd04e7c3b6841
