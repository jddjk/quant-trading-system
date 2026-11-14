# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $100,466.21 (+0.47%)** | Cash $15,274.77

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.5% | 26.4% | 6.9% | 9.64 | nan | -0.6% | 47.43 |
| SPY | 2.6% | 263.7% | 20.0% | 8.35 | 53.88 | -0.7% | 368.31 |
| QQQ | 3.6% | 502.0% | 33.0% | 6.62 | 22.50 | -1.5% | 330.40 |
| 60/40 | 0.8% | 46.8% | 14.0% | 5.28 | 77.37 | -0.8% | 56.87 |
| EW universe | 3.2% | 398.3% | 27.6% | 7.22 | 75.44 | -1.3% | 305.43 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $90.04 | 13.6% |
| TLT | 127.644 | $79.38 | 10.1% |
| SHY | 85.753 | $81.17 | 6.9% |
| COP | 40.757 | $142.28 | 5.8% |
| KO | 52.143 | $99.25 | 5.2% |
| DUK | 38.805 | $129.16 | 5.0% |
| UNP | 12.797 | $302.44 | 3.9% |
| PANW | 11.785 | $322.66 | 3.8% |
| HON | 15.863 | $222.46 | 3.5% |
| LQD | 33.394 | $102.81 | 3.4% |
| CL | 32.089 | $99.67 | 3.2% |
| GD | 8.634 | $363.46 | 3.1% |
| CVX | 13.259 | $219.89 | 2.9% |
| ABBV | 8.509 | $294.45 | 2.5% |
| META | 3.901 | $623.61 | 2.4% |
| COST | 1.740 | $1,106.21 | 1.9% |
| LMT | 3.035 | $596.04 | 1.8% |
| SNOW | 5.108 | $298.70 | 1.5% |
| PEP | 9.819 | $145.44 | 1.4% |
| RTX | 5.883 | $198.58 | 1.2% |
| AAPL | 2.540 | $356.27 | 0.9% |
| QBTS | 83.934 | $9.84 | 0.8% |

## Orders queued for next open

CVX 6.3%, COP 6.2%, KO 6.0%, ADBE 5.4%, LMT 5.0%, FTNT 5.0%, GD 5.0%, CL 5.0%, V 5.0%, DUK 5.0%, UNP 5.0%, HON 5.0%, MU 4.1%, XOM 4.1%, VZ 3.2%, SO 2.9%, PEP 2.9%, REGN 2.8%, COST 2.7%, RTX 1.8%, PFE 1.4%, SBUX 1.4%, NOC 0.9%, AAPL 0.9%, MA 0.9%, MDLZ 0.8%, BA 0.4%, CAT 0.1%, IEF 0.0%, TLT 0.0%, LQD 0.0%, SHY 0.0%
