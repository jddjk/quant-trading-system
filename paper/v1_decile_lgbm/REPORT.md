# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `584ceae036a97307`

**NAV: $96,656.33 (-3.34%)** | Cash $14,584.08

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.3% | -25.6% | 7.9% | -3.08 | -3.96 | -4.8% | -5.29 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $90.95 | 14.1% |
| TLT | 127.418 | $80.34 | 10.6% |
| SHY | 84.182 | $81.11 | 7.1% |
| SO | 56.746 | $91.78 | 5.4% |
| HON | 22.449 | $227.50 | 5.3% |
| BKNG | 32.773 | $153.22 | 5.2% |
| LULU | 55.057 | $90.66 | 5.2% |
| GD | 13.184 | $367.42 | 5.0% |
| PFE | 186.910 | $25.79 | 5.0% |
| MS | 27.951 | $168.21 | 4.9% |
| BLK | 4.173 | $1,106.31 | 4.8% |
| DE | 7.172 | $622.73 | 4.6% |
| LQD | 33.121 | $103.20 | 3.5% |
| VRTX | 4.244 | $524.96 | 2.3% |
| GS | 1.702 | $822.92 | 1.4% |
| TMO | 0.719 | $712.39 | 0.5% |

## Orders queued for next open

none
