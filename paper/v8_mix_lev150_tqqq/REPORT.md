# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 4 | **Fingerprint:** `b919b44384678917`

**NAV: $100,536.69 (+0.54%)** | Cash $646.69

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.5% | 56.8% | 2.1% | 17.89 | nan | 0.0% | nan |
| SPY | 5.4% | 8308.3% | 22.1% | 20.17 | nan | 0.0% | nan |
| QQQ | 6.3% | 16793.4% | 34.5% | 15.21 | nan | 0.0% | nan |
| 60/40 | 2.9% | 1030.8% | 11.6% | 21.05 | nan | 0.0% | nan |
| EW universe | 5.6% | 9559.1% | 22.5% | 20.64 | nan | 0.0% | nan |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 951.971 | $81.05 | 76.7% |
| PLTR | 6.019 | $207.04 | 1.2% |
| FTNT | 6.349 | $195.13 | 1.2% |
| GE | 3.496 | $349.22 | 1.2% |
| CSCO | 9.267 | $131.50 | 1.2% |
| AVGO | 3.041 | $399.79 | 1.2% |
| MELI | 0.792 | $1,488.75 | 1.2% |
| META | 1.626 | $722.49 | 1.2% |
| SNOW | 3.928 | $296.92 | 1.2% |
| V | 2.693 | $432.70 | 1.2% |
| ETN | 3.449 | $337.04 | 1.2% |
| SBUX | 11.214 | $103.44 | 1.2% |
| MA | 1.757 | $658.99 | 1.2% |
| TMO | 1.591 | $721.57 | 1.1% |
| GS | 1.391 | $820.70 | 1.1% |
| AMGN | 2.419 | $470.13 | 1.1% |
| REGN | 1.095 | $1,029.86 | 1.1% |
| LULU | 12.431 | $89.94 | 1.1% |
| NKE | 33.343 | $32.39 | 1.1% |
| INTU | 3.893 | $276.47 | 1.1% |
| RKLB | 9.788 | $61.12 | 0.6% |

## Orders queued for next open

none
