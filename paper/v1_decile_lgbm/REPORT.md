# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `584ceae036a97307`

**NAV: $97,801.17 (-2.20%)** | Cash $14,089.99

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.2% | -15.6% | 7.8% | -2.07 | -2.53 | -4.8% | -3.23 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.1%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $90.73 | 13.9% |
| TLT | 127.418 | $79.67 | 10.4% |
| SHY | 84.182 | $81.13 | 7.0% |
| SO | 56.746 | $94.38 | 5.5% |
| LULU | 55.057 | $96.18 | 5.4% |
| HON | 22.449 | $234.48 | 5.4% |
| GD | 13.184 | $381.32 | 5.1% |
| PFE | 186.910 | $26.71 | 5.1% |
| VRTX | 9.188 | $525.41 | 4.9% |
| BLK | 4.173 | $1,142.03 | 4.9% |
| MS | 27.951 | $168.66 | 4.8% |
| DE | 7.172 | $641.24 | 4.7% |
| LQD | 33.121 | $103.04 | 3.5% |
| LMT | 4.522 | $624.79 | 2.9% |
| GS | 2.457 | $819.19 | 2.1% |

## Orders queued for next open

none
