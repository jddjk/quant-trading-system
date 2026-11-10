# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `584ceae036a97307`

**NAV: $100,381.08 (+0.38%)** | Cash $15,083.92

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.9, VIX/VIX3M 0.96, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.97, shift (Mahalanobis^2) 11.5
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $91.80 | 13.9% |
| TLT | 127.644 | $81.96 | 10.4% |
| SHY | 85.753 | $81.59 | 7.0% |
| UNP | 18.578 | $297.01 | 5.5% |
| TMO | 7.151 | $721.63 | 5.1% |
| HON | 22.449 | $229.00 | 5.1% |
| LMT | 8.733 | $588.19 | 5.1% |
| BLK | 4.182 | $1,214.71 | 5.1% |
| CL | 51.414 | $97.94 | 5.0% |
| REGN | 5.421 | $919.96 | 5.0% |
| NEE | 57.071 | $86.86 | 4.9% |
| PFE | 168.976 | $29.23 | 4.9% |
| GOOGL | 13.441 | $288.15 | 3.9% |
| LQD | 33.394 | $104.67 | 3.5% |
| JNJ | 1.946 | $282.11 | 0.5% |

## Orders queued for next open

none
