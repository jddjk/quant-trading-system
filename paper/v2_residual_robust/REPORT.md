# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $97,751.88 (-2.25%)** | Cash $14,073.16

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -7.4% | -43.5% | 15.4% | -3.62 | -3.12 | -8.1% | -5.38 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.6% | 0.99 | 1.73 | -10.8% | 2.66 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 91.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $90.72 | 14.0% |
| TLT | 127.818 | $79.67 | 10.4% |
| SHY | 84.446 | $81.12 | 7.0% |
| PG | 31.120 | $175.35 | 5.6% |
| SO | 57.340 | $94.43 | 5.5% |
| DUK | 40.770 | $129.10 | 5.4% |
| BRK-B | 8.768 | $589.19 | 5.3% |
| NEE | 60.382 | $84.14 | 5.2% |
| KO | 51.268 | $94.86 | 5.0% |
| CVX | 18.632 | $213.21 | 4.1% |
| GD | 9.981 | $380.61 | 3.9% |
| LQD | 33.225 | $102.92 | 3.5% |
| MDLZ | 25.785 | $64.32 | 1.7% |
| NOC | 2.643 | $580.26 | 1.6% |
| PFE | 52.650 | $26.72 | 1.4% |
| CL | 14.420 | $95.72 | 1.4% |
| COST | 1.166 | $1,053.08 | 1.3% |
| MA | 1.777 | $682.01 | 1.2% |
| WMT | 8.535 | $124.33 | 1.1% |
| XOM | 6.502 | $161.40 | 1.1% |

## Orders queued for next open

none
