# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $100,404.48 (+0.40%)** | Cash $15,220.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.4% | 66.3% | 7.2% | 24.29 | nan | -0.1% | 553.45 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $91.01 | 13.8% |
| TLT | 127.644 | $80.88 | 10.3% |
| SHY | 85.753 | $81.32 | 6.9% |
| COP | 40.757 | $135.59 | 5.5% |
| KO | 52.143 | $96.91 | 5.0% |
| DUK | 38.805 | $128.94 | 5.0% |
| UNP | 12.797 | $300.62 | 3.8% |
| PANW | 11.785 | $326.36 | 3.8% |
| HON | 15.863 | $228.22 | 3.6% |
| LQD | 33.394 | $103.88 | 3.5% |
| GD | 8.634 | $367.44 | 3.2% |
| CL | 32.089 | $98.09 | 3.1% |
| CVX | 13.259 | $211.22 | 2.8% |
| META | 3.901 | $641.39 | 2.5% |
| ABBV | 8.509 | $293.89 | 2.5% |
| COST | 1.740 | $1,066.14 | 1.8% |
| LMT | 3.035 | $603.12 | 1.8% |
| SNOW | 5.108 | $295.76 | 1.5% |
| PEP | 9.819 | $143.61 | 1.4% |
| RTX | 5.883 | $200.27 | 1.2% |
| AAPL | 2.540 | $348.51 | 0.9% |
| QBTS | 83.934 | $10.48 | 0.9% |

## Orders queued for next open

none
