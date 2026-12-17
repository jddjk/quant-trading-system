# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $95,989.84 (-4.01%)** | Cash $14,295.64

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.0% | -31.8% | 6.4% | -5.90 | -7.50 | -4.7% | -6.74 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 93.4%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $91.79 | 14.4% |
| TLT | 127.818 | $81.64 | 10.9% |
| SHY | 84.446 | $81.50 | 7.2% |
| SO | 57.340 | $90.74 | 5.4% |
| DUK | 40.770 | $123.92 | 5.3% |
| BRK-B | 8.768 | $558.17 | 5.1% |
| NEE | 60.382 | $80.09 | 5.0% |
| KO | 51.268 | $93.14 | 5.0% |
| GD | 12.188 | $358.98 | 4.6% |
| PG | 21.976 | $172.78 | 4.0% |
| CVX | 18.632 | $192.81 | 3.7% |
| LQD | 33.225 | $103.65 | 3.6% |
| PFE | 125.401 | $25.50 | 3.3% |
| NOC | 2.643 | $544.36 | 1.5% |
| CL | 14.420 | $94.25 | 1.4% |
| MA | 1.777 | $642.64 | 1.2% |
| WMT | 8.535 | $119.43 | 1.1% |
| XOM | 6.502 | $146.90 | 1.0% |
| MDLZ | 13.916 | $62.59 | 0.9% |
| ABBV | 2.050 | $284.50 | 0.6% |

## Orders queued for next open

none
