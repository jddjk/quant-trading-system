# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `584ceae036a97307`

**NAV: $95,749.76 (-4.25%)** | Cash $14,584.08

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.3% | -33.3% | 7.7% | -5.16 | -6.24 | -4.8% | -6.89 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 94.5%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $91.79 | 14.4% |
| TLT | 127.418 | $81.64 | 10.9% |
| SHY | 84.182 | $81.50 | 7.2% |
| SO | 56.746 | $90.74 | 5.4% |
| LULU | 55.057 | $90.50 | 5.2% |
| HON | 22.449 | $215.94 | 5.1% |
| BKNG | 32.773 | $146.09 | 5.0% |
| PFE | 186.910 | $25.50 | 5.0% |
| GD | 13.184 | $358.98 | 4.9% |
| BLK | 4.173 | $1,082.60 | 4.7% |
| MS | 27.951 | $161.36 | 4.7% |
| DE | 7.172 | $604.01 | 4.5% |
| LQD | 33.121 | $103.65 | 3.6% |
| VRTX | 4.244 | $516.94 | 2.3% |
| GS | 1.702 | $792.94 | 1.4% |
| TMO | 0.719 | $698.45 | 0.5% |

## Orders queued for next open

none
