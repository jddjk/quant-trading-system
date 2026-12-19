# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 3 | **Fingerprint:** `b919b44384678917`

**NAV: $100,399.19 (+0.40%)** | Cash $644.50

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.4% | 65.2% | 2.8% | 83.93 | nan | 0.0% | nan |
| SPY | 4.5% | 25142.1% | 24.2% | 27.39 | nan | 0.0% | nan |
| QQQ | 6.1% | 173241.2% | 32.3% | 26.63 | nan | 0.0% | nan |
| 60/40 | 2.3% | 1713.4% | 12.4% | 32.31 | nan | 0.0% | nan |
| EW universe | 5.1% | 53905.1% | 16.8% | 45.63 | nan | 0.0% | nan |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 951.971 | $81.11 | 76.9% |
| PLTR | 6.019 | $204.26 | 1.2% |
| CSCO | 9.267 | $130.97 | 1.2% |
| FTNT | 6.349 | $189.82 | 1.2% |
| AVGO | 3.041 | $391.05 | 1.2% |
| GE | 3.496 | $339.44 | 1.2% |
| SBUX | 11.214 | $104.88 | 1.2% |
| META | 1.626 | $712.46 | 1.2% |
| SNOW | 3.928 | $294.88 | 1.2% |
| ETN | 3.449 | $335.34 | 1.2% |
| V | 2.693 | $428.21 | 1.1% |
| MELI | 0.792 | $1,456.64 | 1.1% |
| AMGN | 2.419 | $475.54 | 1.1% |
| MA | 1.757 | $654.80 | 1.1% |
| GS | 1.391 | $822.92 | 1.1% |
| TMO | 1.591 | $712.39 | 1.1% |
| REGN | 1.095 | $1,029.90 | 1.1% |
| LULU | 12.431 | $90.66 | 1.1% |
| INTU | 3.893 | $277.76 | 1.1% |
| NKE | 33.343 | $31.75 | 1.1% |
| RKLB | 9.788 | $59.93 | 0.6% |

## Orders queued for next open

none
