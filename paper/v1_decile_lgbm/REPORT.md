# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `584ceae036a97307`

**NAV: $96,896.85 (-3.10%)** | Cash $14,089.99

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.1% | -22.6% | 7.7% | -3.06 | -3.74 | -4.8% | -4.67 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.1%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $90.76 | 14.1% |
| TLT | 127.418 | $79.88 | 10.5% |
| SHY | 84.182 | $81.07 | 7.0% |
| SO | 56.746 | $92.81 | 5.4% |
| HON | 22.449 | $229.11 | 5.3% |
| LULU | 55.057 | $91.71 | 5.2% |
| GD | 13.184 | $378.31 | 5.1% |
| PFE | 186.910 | $26.27 | 5.1% |
| VRTX | 9.188 | $517.44 | 4.9% |
| MS | 27.951 | $167.29 | 4.8% |
| BLK | 4.173 | $1,118.57 | 4.8% |
| DE | 7.172 | $630.77 | 4.7% |
| LQD | 33.121 | $102.92 | 3.5% |
| LMT | 4.522 | $614.74 | 2.9% |
| GS | 2.457 | $811.48 | 2.1% |

## Orders queued for next open

none
