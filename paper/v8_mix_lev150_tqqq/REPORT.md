# Paper account: `v8_mix_lev150_tqqq`

50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-16 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 6 | **Fingerprint:** `b919b44384678917`

**NAV: $101,482.20 (+1.48%)** | Cash $1,311.24

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.5% | 109.9% | 6.2% | 13.33 | nan | -0.0% | 7839.42 |
| SPY | 5.8% | 1650.7% | 21.8% | 13.08 | nan | -0.4% | 4343.52 |
| QQQ | 6.2% | 1956.1% | 33.7% | 9.18 | nan | -1.3% | 1507.09 |
| 60/40 | 3.2% | 388.9% | 11.7% | 13.40 | nan | -0.2% | 1795.78 |
| EW universe | 5.3% | 1262.7% | 24.7% | 10.71 | nan | -0.8% | 1506.34 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 527.203 | $81.08 | 42.1% |
| TQQQ | 243.543 | $53.72 | 12.9% |
| AVGO | 5.872 | $399.65 | 2.3% |
| LULU | 24.446 | $95.47 | 2.3% |
| ETN | 6.856 | $335.89 | 2.3% |
| GE | 6.465 | $356.07 | 2.3% |
| FTNT | 11.514 | $199.41 | 2.3% |
| PLTR | 11.005 | $207.83 | 2.3% |
| NKE | 69.210 | $33.01 | 2.3% |
| AMGN | 4.821 | $473.88 | 2.3% |
| MELI | 1.505 | $1,517.36 | 2.2% |
| REGN | 2.187 | $1,043.34 | 2.2% |
| SBUX | 21.586 | $105.40 | 2.2% |
| CSCO | 17.356 | $131.09 | 2.2% |
| MA | 3.362 | $673.37 | 2.2% |
| GS | 2.775 | $815.61 | 2.2% |
| V | 5.134 | $440.76 | 2.2% |
| TMO | 3.142 | $719.78 | 2.2% |
| SNOW | 7.714 | $292.95 | 2.2% |
| META | 3.078 | $730.22 | 2.2% |
| INTU | 7.603 | $279.00 | 2.1% |
| RKLB | 19.325 | $57.40 | 1.1% |

## Orders queued for next open

none
