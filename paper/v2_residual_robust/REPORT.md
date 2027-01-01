# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $97,234.21 (-2.77%)** | Cash $5,440.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.8% | -17.8% | 21.4% | -0.83 | -1.02 | -8.1% | -2.20 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 91.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| DUK | 47.117 | $127.99 | 6.2% |
| PG | 34.537 | $173.85 | 6.2% |
| SO | 63.818 | $93.27 | 6.1% |
| BRK-B | 9.952 | $591.36 | 6.1% |
| NEE | 60.382 | $83.12 | 5.2% |
| LMT | 7.801 | $634.31 | 5.1% |
| NOC | 8.412 | $587.76 | 5.1% |
| CVX | 22.769 | $213.12 | 5.0% |
| KO | 51.268 | $94.11 | 5.0% |
| ADBE | 23.885 | $201.79 | 5.0% |
| AAPL | 13.273 | $339.98 | 4.6% |
| COST | 3.797 | $1,053.83 | 4.1% |
| GD | 9.981 | $382.86 | 3.9% |
| XOM | 22.222 | $161.81 | 3.7% |
| PFE | 114.215 | $26.55 | 3.1% |
| MS | 15.424 | $164.37 | 2.6% |
| COP | 17.663 | $138.39 | 2.5% |
| CL | 22.874 | $94.20 | 2.2% |
| MA | 3.153 | $676.52 | 2.2% |
| MDLZ | 25.785 | $63.17 | 1.7% |
| MSFT | 3.350 | $462.17 | 1.6% |
| LULU | 14.267 | $97.86 | 1.4% |
| NKE | 42.128 | $32.47 | 1.4% |
| WMT | 8.535 | $123.30 | 1.1% |
| AXP | 2.976 | $301.47 | 0.9% |
| BA | 5.358 | $160.59 | 0.9% |
| RTX | 4.052 | $209.30 | 0.9% |
| UNP | 2.343 | $291.18 | 0.7% |

## Orders queued for next open

none
