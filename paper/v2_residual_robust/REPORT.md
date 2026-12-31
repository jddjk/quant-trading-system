# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $97,725.07 (-2.27%)** | Cash $14,073.16

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.3% | -15.3% | 21.7% | -0.66 | -0.80 | -8.1% | -1.89 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 91.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.793 | $90.51 | 14.0% |
| TLT | 127.818 | $79.45 | 10.4% |
| SHY | 84.446 | $81.11 | 7.0% |
| PG | 31.120 | $175.31 | 5.6% |
| SO | 57.340 | $94.09 | 5.5% |
| DUK | 40.770 | $128.91 | 5.4% |
| BRK-B | 8.768 | $590.88 | 5.3% |
| NEE | 60.382 | $84.15 | 5.2% |
| KO | 51.268 | $94.70 | 5.0% |
| CVX | 18.632 | $215.13 | 4.1% |
| GD | 9.981 | $380.47 | 3.9% |
| LQD | 33.225 | $102.78 | 3.5% |
| MDLZ | 25.785 | $64.40 | 1.7% |
| NOC | 2.643 | $582.75 | 1.6% |
| PFE | 52.650 | $26.67 | 1.4% |
| CL | 14.420 | $95.80 | 1.4% |
| COST | 1.166 | $1,056.83 | 1.3% |
| MA | 1.777 | $683.18 | 1.2% |
| WMT | 8.535 | $124.61 | 1.1% |
| XOM | 6.502 | $162.84 | 1.1% |

## Orders queued for next open

DUK 6.2%, PG 6.2%, SO 6.1%, BRK-B 6.0%, NEE 5.0%, LMT 5.0%, CVX 5.0%, ADBE 5.0%, NOC 5.0%, KO 5.0%, AAPL 4.7%, GD 4.2%, COST 4.1%, XOM 3.7%, PFE 3.1%, MS 2.6%, COP 2.5%, CL 2.2%, MA 2.2%, MDLZ 2.0%, MSFT 1.6%, NKE 1.4%, LULU 1.4%, WMT 1.2%, AXP 0.9%, BA 0.9%, RTX 0.9%, UNP 0.7%, IEF 0.0%, TLT 0.0%, LQD 0.0%, SHY 0.0%
