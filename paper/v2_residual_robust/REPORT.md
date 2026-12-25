# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $97,331.82 (-2.67%)** | Cash $14,073.16

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.7% | -19.2% | 6.5% | -3.09 | -3.96 | -4.7% | -4.07 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 91.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $90.75 | 14.1% |
| TLT | 127.818 | $79.89 | 10.5% |
| SHY | 84.446 | $81.08 | 7.0% |
| PG | 31.120 | $175.13 | 5.6% |
| SO | 57.340 | $93.43 | 5.5% |
| DUK | 40.770 | $127.59 | 5.3% |
| BRK-B | 8.768 | $585.42 | 5.3% |
| NEE | 60.382 | $83.53 | 5.2% |
| KO | 51.268 | $93.59 | 4.9% |
| CVX | 18.632 | $208.50 | 4.0% |
| GD | 9.981 | $379.17 | 3.9% |
| LQD | 33.225 | $103.03 | 3.5% |
| MDLZ | 25.785 | $63.27 | 1.7% |
| NOC | 2.643 | $578.61 | 1.6% |
| PFE | 52.650 | $26.45 | 1.4% |
| CL | 14.420 | $95.81 | 1.4% |
| COST | 1.166 | $1,046.57 | 1.3% |
| MA | 1.777 | $673.37 | 1.2% |
| WMT | 8.535 | $123.35 | 1.1% |
| XOM | 6.502 | $159.18 | 1.1% |

## Orders queued for next open

none
