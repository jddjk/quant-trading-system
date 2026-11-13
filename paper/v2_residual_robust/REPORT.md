# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $100,736.97 (+0.74%)** | Cash $15,220.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.7% | 85.3% | 5.3% | 32.53 | nan | -0.1% | 712.03 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $90.94 | 13.7% |
| TLT | 127.644 | $80.92 | 10.3% |
| SHY | 85.753 | $81.31 | 6.9% |
| COP | 40.757 | $137.86 | 5.6% |
| KO | 52.143 | $97.57 | 5.1% |
| DUK | 38.805 | $128.77 | 5.0% |
| PANW | 11.785 | $334.47 | 3.9% |
| UNP | 12.797 | $302.11 | 3.8% |
| HON | 15.863 | $227.64 | 3.6% |
| LQD | 33.394 | $103.96 | 3.4% |
| GD | 8.634 | $367.22 | 3.1% |
| CL | 32.089 | $98.00 | 3.1% |
| CVX | 13.259 | $213.28 | 2.8% |
| ABBV | 8.509 | $294.98 | 2.5% |
| META | 3.901 | $628.77 | 2.4% |
| COST | 1.740 | $1,087.61 | 1.9% |
| LMT | 3.035 | $610.05 | 1.8% |
| SNOW | 5.108 | $301.22 | 1.5% |
| PEP | 9.819 | $143.94 | 1.4% |
| RTX | 5.883 | $201.29 | 1.2% |
| AAPL | 2.540 | $355.63 | 0.9% |
| QBTS | 83.934 | $10.65 | 0.9% |

## Orders queued for next open

none
