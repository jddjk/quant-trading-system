# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `584ceae036a97307`

**NAV: $100,221.93 (+0.22%)** | Cash $15,083.92

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.2% | 32.2% | 6.1% | 26.24 | nan | -0.2% | 203.25 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $91.01 | 13.8% |
| TLT | 127.644 | $80.88 | 10.3% |
| SHY | 85.753 | $81.32 | 7.0% |
| UNP | 18.578 | $300.62 | 5.6% |
| LMT | 8.733 | $603.12 | 5.3% |
| TMO | 7.151 | $718.20 | 5.1% |
| HON | 22.449 | $228.22 | 5.1% |
| BLK | 4.182 | $1,222.15 | 5.1% |
| CL | 51.414 | $98.09 | 5.0% |
| REGN | 5.421 | $916.06 | 5.0% |
| PFE | 168.976 | $29.36 | 5.0% |
| NEE | 57.071 | $86.27 | 4.9% |
| GOOGL | 13.441 | $287.38 | 3.9% |
| LQD | 33.394 | $103.88 | 3.5% |
| JNJ | 1.946 | $280.78 | 0.5% |

## Orders queued for next open

none
