# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `584ceae036a97307`

**NAV: $97,886.85 (-2.11%)** | Cash $14,089.99

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.1% | -14.6% | 7.7% | -1.94 | -2.34 | -4.8% | -3.03 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.8% | 0.98 | 1.72 | -10.9% | 2.64 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.1%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $90.72 | 13.9% |
| TLT | 127.418 | $79.67 | 10.4% |
| SHY | 84.182 | $81.12 | 7.0% |
| LULU | 55.057 | $99.08 | 5.6% |
| SO | 56.746 | $94.43 | 5.5% |
| HON | 22.449 | $234.90 | 5.4% |
| GD | 13.184 | $380.61 | 5.1% |
| PFE | 186.910 | $26.72 | 5.1% |
| VRTX | 9.188 | $522.51 | 4.9% |
| BLK | 4.173 | $1,141.53 | 4.9% |
| MS | 27.951 | $167.95 | 4.8% |
| DE | 7.172 | $639.28 | 4.7% |
| LQD | 33.121 | $102.92 | 3.5% |
| LMT | 4.522 | $623.61 | 2.9% |
| GS | 2.457 | $817.37 | 2.1% |

## Orders queued for next open

none
