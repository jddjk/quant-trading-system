# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `584ceae036a97307`

**NAV: $100,617.73 (+0.62%)** | Cash $15,083.92

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.6% | 67.7% | 5.0% | 37.45 | nan | -0.2% | 427.33 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $90.94 | 13.8% |
| TLT | 127.644 | $80.92 | 10.3% |
| SHY | 85.753 | $81.31 | 6.9% |
| UNP | 18.578 | $302.11 | 5.6% |
| LMT | 8.733 | $610.05 | 5.3% |
| REGN | 5.421 | $959.41 | 5.2% |
| TMO | 7.151 | $717.71 | 5.1% |
| BLK | 4.182 | $1,226.31 | 5.1% |
| HON | 22.449 | $227.64 | 5.1% |
| CL | 51.414 | $98.00 | 5.0% |
| PFE | 168.976 | $29.45 | 4.9% |
| NEE | 57.071 | $85.99 | 4.9% |
| GOOGL | 13.441 | $293.45 | 3.9% |
| LQD | 33.394 | $103.96 | 3.5% |
| JNJ | 1.946 | $280.41 | 0.5% |

## Orders queued for next open

none
