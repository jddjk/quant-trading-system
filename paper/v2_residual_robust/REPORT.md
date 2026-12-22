# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $96,656.32 (-3.34%)** | Cash $14,295.64

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.3% | -24.8% | 6.4% | -4.13 | -5.28 | -4.7% | -5.27 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 93.3%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $90.72 | 14.2% |
| TLT | 127.818 | $79.98 | 10.6% |
| SHY | 84.446 | $81.05 | 7.1% |
| SO | 57.340 | $92.14 | 5.5% |
| DUK | 40.770 | $125.64 | 5.3% |
| BRK-B | 8.768 | $577.74 | 5.2% |
| NEE | 60.382 | $82.23 | 5.1% |
| KO | 51.268 | $92.78 | 4.9% |
| GD | 12.188 | $374.88 | 4.7% |
| CVX | 18.632 | $204.29 | 3.9% |
| PG | 21.976 | $173.06 | 3.9% |
| LQD | 33.225 | $102.97 | 3.5% |
| PFE | 125.401 | $26.11 | 3.4% |
| NOC | 2.643 | $566.83 | 1.5% |
| CL | 14.420 | $94.53 | 1.4% |
| MA | 1.777 | $658.99 | 1.2% |
| WMT | 8.535 | $121.66 | 1.1% |
| XOM | 6.502 | $155.90 | 1.0% |
| MDLZ | 13.916 | $62.71 | 0.9% |
| ABBV | 2.050 | $287.33 | 0.6% |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, PG 5.6%, BRK-B 5.6%, SO 5.5%, DUK 5.4%, NEE 5.0%, KO 4.9%, GD 3.9%, CVX 3.7%, LQD 3.5%, MDLZ 1.7%, NOC 1.5%, PFE 1.4%, CL 1.4%, COST 1.3%, MA 1.2%, XOM 1.0%, WMT 0.6%, LMT 0.2%, AAPL 0.1%
