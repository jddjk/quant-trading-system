# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $97,106.89 (-2.89%)** | Cash $14,073.16

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.9% | -21.2% | 6.5% | -3.42 | -4.43 | -4.7% | -4.51 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 91.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $90.76 | 14.1% |
| TLT | 127.818 | $79.88 | 10.5% |
| SHY | 84.446 | $81.07 | 7.1% |
| PG | 31.120 | $173.94 | 5.6% |
| SO | 57.340 | $92.81 | 5.5% |
| DUK | 40.770 | $126.88 | 5.3% |
| BRK-B | 8.768 | $584.17 | 5.3% |
| NEE | 60.382 | $83.04 | 5.2% |
| KO | 51.268 | $93.28 | 4.9% |
| CVX | 18.632 | $208.29 | 4.0% |
| GD | 9.981 | $378.31 | 3.9% |
| LQD | 33.225 | $102.92 | 3.5% |
| MDLZ | 25.785 | $62.66 | 1.7% |
| NOC | 2.643 | $577.40 | 1.6% |
| PFE | 52.650 | $26.27 | 1.4% |
| CL | 14.420 | $95.11 | 1.4% |
| COST | 1.166 | $1,047.70 | 1.3% |
| MA | 1.777 | $669.88 | 1.2% |
| WMT | 8.535 | $122.94 | 1.1% |
| XOM | 6.502 | $158.67 | 1.1% |

## Orders queued for next open

none
