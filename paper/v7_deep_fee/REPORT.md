# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 3 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $102,104.53 (+2.10%)** | Cash $5,931.98

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.1% | 1279.3% | 19.1% | 19.84 | nan | 0.0% | nan |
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
| MU | 6.969 | $811.30 | 5.5% |
| ZS | 29.025 | $193.79 | 5.5% |
| ON | 74.184 | $73.62 | 5.3% |
| LULU | 49.964 | $107.45 | 5.3% |
| REGN | 5.462 | $959.41 | 5.1% |
| FTNT | 40.816 | $128.10 | 5.1% |
| DDOG | 28.260 | $184.38 | 5.1% |
| SNOW | 17.219 | $301.22 | 5.1% |
| CSCO | 51.372 | $100.76 | 5.1% |
| PANW | 15.401 | $334.47 | 5.0% |
| GE | 14.925 | $342.75 | 5.0% |
| CRWD | 22.250 | $229.06 | 5.0% |
| DE | 7.271 | $691.75 | 4.9% |
| MELI | 3.307 | $1,512.02 | 4.9% |
| CL | 50.803 | $98.00 | 4.9% |
| TMO | 6.930 | $717.71 | 4.9% |
| ISRG | 10.858 | $449.53 | 4.8% |
| NKE | 126.904 | $38.32 | 4.8% |
| ETN | 8.127 | $360.62 | 2.9% |

## Orders queued for next open

none
