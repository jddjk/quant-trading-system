# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `584ceae036a97307`

**NAV: $96,332.03 (-3.67%)** | Cash $14,584.08

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.7% | -28.6% | 7.9% | -3.94 | -4.97 | -4.8% | -5.90 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $91.17 | 14.2% |
| TLT | 127.418 | $80.58 | 10.7% |
| SHY | 84.182 | $81.36 | 7.1% |
| SO | 56.746 | $91.70 | 5.4% |
| LULU | 55.057 | $92.37 | 5.3% |
| HON | 22.449 | $221.11 | 5.2% |
| PFE | 186.910 | $26.01 | 5.0% |
| BKNG | 32.773 | $148.21 | 5.0% |
| GD | 13.184 | $359.28 | 4.9% |
| MS | 27.951 | $167.80 | 4.9% |
| BLK | 4.173 | $1,093.04 | 4.7% |
| DE | 7.172 | $613.52 | 4.6% |
| LQD | 33.121 | $103.45 | 3.6% |
| VRTX | 4.244 | $528.35 | 2.3% |
| GS | 1.702 | $814.51 | 1.4% |
| TMO | 0.719 | $712.05 | 0.5% |

## Orders queued for next open

none
