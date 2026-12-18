# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $96,145.27 (-3.85%)** | Cash $14,295.64

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.9% | -29.8% | 6.4% | -5.21 | -6.66 | -4.7% | -6.32 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 93.3%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $91.17 | 14.3% |
| TLT | 127.818 | $80.58 | 10.7% |
| SHY | 84.446 | $81.36 | 7.1% |
| SO | 57.340 | $91.70 | 5.5% |
| DUK | 40.770 | $125.28 | 5.3% |
| BRK-B | 8.768 | $566.62 | 5.2% |
| NEE | 60.382 | $81.33 | 5.1% |
| KO | 51.268 | $92.79 | 4.9% |
| GD | 12.188 | $359.28 | 4.6% |
| PG | 21.976 | $171.90 | 3.9% |
| CVX | 18.632 | $196.74 | 3.8% |
| LQD | 33.225 | $103.45 | 3.6% |
| PFE | 125.401 | $26.01 | 3.4% |
| NOC | 2.643 | $546.71 | 1.5% |
| CL | 14.420 | $94.25 | 1.4% |
| MA | 1.777 | $645.77 | 1.2% |
| WMT | 8.535 | $120.12 | 1.1% |
| XOM | 6.502 | $150.13 | 1.0% |
| MDLZ | 13.916 | $62.62 | 0.9% |
| ABBV | 2.050 | $284.88 | 0.6% |

## Orders queued for next open

none
