# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `584ceae036a97307`

**NAV: $99,839.54 (-0.16%)** | Cash $15,099.64

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.2% | -7.8% | 7.2% | 3.34 | 4.79 | -0.8% | -10.05 |
| SPY | 2.6% | 263.7% | 20.0% | 8.35 | 53.88 | -0.7% | 368.31 |
| QQQ | 3.6% | 502.0% | 33.0% | 6.62 | 22.50 | -1.5% | 330.40 |
| 60/40 | 0.8% | 46.8% | 14.0% | 5.28 | 77.37 | -0.8% | 56.87 |
| EW universe | 3.2% | 398.3% | 27.6% | 7.22 | 75.44 | -1.3% | 305.43 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $90.04 | 13.7% |
| TLT | 127.644 | $79.38 | 10.1% |
| SHY | 85.753 | $81.17 | 7.0% |
| UNP | 18.578 | $302.44 | 5.6% |
| LMT | 8.733 | $596.04 | 5.2% |
| REGN | 5.421 | $955.47 | 5.2% |
| CL | 51.414 | $99.67 | 5.1% |
| BLK | 4.182 | $1,222.91 | 5.1% |
| TMO | 7.151 | $700.22 | 5.0% |
| HON | 22.449 | $222.46 | 5.0% |
| PFE | 168.976 | $28.89 | 4.9% |
| NEE | 57.071 | $85.12 | 4.9% |
| GOOGL | 13.441 | $295.77 | 4.0% |
| LQD | 33.394 | $102.81 | 3.4% |
| JNJ | 1.946 | $285.75 | 0.6% |

## Orders queued for next open

COP 5.9%, LULU 5.7%, REGN 5.0%, CL 5.0%, MRK 5.0%, LMT 5.0%, ETN 5.0%, FTNT 5.0%, UNP 5.0%, HON 5.0%, TMO 5.0%, BLK 5.0%, MCHP 5.0%, GD 5.0%, MDLZ 5.0%, PFE 5.0%, NEE 4.9%, GOOGL 4.0%, ADBE 3.8%, MU 0.8%, IEF 0.0%, TLT 0.0%, LQD 0.0%, SHY 0.0%
