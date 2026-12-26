# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $97,672.91 (-2.33%)** | Cash $14,073.16

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.3% | -16.5% | 6.5% | -2.68 | -3.42 | -4.7% | -3.49 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 91.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $90.73 | 14.0% |
| TLT | 127.818 | $79.67 | 10.4% |
| SHY | 84.446 | $81.13 | 7.0% |
| PG | 31.120 | $176.49 | 5.6% |
| SO | 57.340 | $94.38 | 5.5% |
| DUK | 40.770 | $129.14 | 5.4% |
| BRK-B | 8.768 | $587.84 | 5.3% |
| NEE | 60.382 | $83.95 | 5.2% |
| KO | 51.268 | $94.07 | 4.9% |
| CVX | 18.632 | $209.73 | 4.0% |
| GD | 9.981 | $381.32 | 3.9% |
| LQD | 33.225 | $103.04 | 3.5% |
| MDLZ | 25.785 | $63.89 | 1.7% |
| NOC | 2.643 | $582.24 | 1.6% |
| PFE | 52.650 | $26.71 | 1.4% |
| CL | 14.420 | $96.31 | 1.4% |
| COST | 1.166 | $1,051.81 | 1.3% |
| MA | 1.777 | $685.49 | 1.2% |
| WMT | 8.535 | $124.71 | 1.1% |
| XOM | 6.502 | $160.16 | 1.1% |

## Orders queued for next open

none
