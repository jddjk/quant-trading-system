# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $96,544.36 (-3.46%)** | Cash $14,295.64

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.5% | -26.3% | 6.5% | -3.89 | -5.24 | -4.7% | -5.59 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 93.3%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $90.95 | 14.2% |
| TLT | 127.818 | $80.34 | 10.6% |
| SHY | 84.446 | $81.11 | 7.1% |
| SO | 57.340 | $91.78 | 5.5% |
| DUK | 40.770 | $125.48 | 5.3% |
| BRK-B | 8.768 | $576.17 | 5.2% |
| NEE | 60.382 | $82.24 | 5.1% |
| KO | 51.268 | $93.38 | 5.0% |
| GD | 12.188 | $367.42 | 4.6% |
| PG | 21.976 | $174.28 | 4.0% |
| CVX | 18.632 | $200.57 | 3.9% |
| LQD | 33.225 | $103.20 | 3.6% |
| PFE | 125.401 | $25.79 | 3.3% |
| NOC | 2.643 | $560.67 | 1.5% |
| CL | 14.420 | $95.20 | 1.4% |
| MA | 1.777 | $654.80 | 1.2% |
| WMT | 8.535 | $121.78 | 1.1% |
| XOM | 6.502 | $154.31 | 1.0% |
| MDLZ | 13.916 | $63.11 | 0.9% |
| ABBV | 2.050 | $285.17 | 0.6% |

## Orders queued for next open

none
