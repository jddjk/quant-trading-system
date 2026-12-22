# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `584ceae036a97307`

**NAV: $96,768.27 (-3.23%)** | Cash $14,584.08

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.2% | -24.1% | 7.8% | -3.23 | -4.00 | -4.8% | -4.98 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $90.72 | 14.1% |
| TLT | 127.418 | $79.98 | 10.5% |
| SHY | 84.182 | $81.05 | 7.1% |
| SO | 56.746 | $92.14 | 5.4% |
| HON | 22.449 | $229.60 | 5.3% |
| BKNG | 32.773 | $151.25 | 5.1% |
| LULU | 55.057 | $89.94 | 5.1% |
| GD | 13.184 | $374.88 | 5.1% |
| PFE | 186.910 | $26.11 | 5.0% |
| MS | 27.951 | $168.40 | 4.9% |
| BLK | 4.173 | $1,117.80 | 4.8% |
| DE | 7.172 | $627.04 | 4.6% |
| LQD | 33.121 | $102.97 | 3.5% |
| VRTX | 4.244 | $524.14 | 2.3% |
| GS | 1.702 | $820.70 | 1.4% |
| TMO | 0.719 | $721.57 | 0.5% |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, GD 5.5%, LULU 5.1%, SO 5.0%, PFE 5.0%, HON 5.0%, MS 5.0%, VRTX 5.0%, BLK 4.8%, DE 4.6%, LQD 3.5%, LMT 2.9%, GS 2.1%
