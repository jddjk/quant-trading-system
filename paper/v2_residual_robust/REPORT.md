# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $96,905.21 (-3.09%)** | Cash $5,063.53

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.1% | -19.3% | 6.3% | -3.04 | -3.83 | -4.7% | -4.09 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ConformalPID): risk multiplier 1.00, realised coverage 91.9%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| DUK | 47.171 | $127.08 | 6.2% |
| PG | 34.509 | $172.63 | 6.1% |
| SO | 63.633 | $92.63 | 6.1% |
| BRK-B | 8.768 | $587.01 | 5.3% |
| NEE | 60.382 | $82.25 | 5.1% |
| NOC | 8.412 | $586.22 | 5.1% |
| CVX | 22.769 | $215.87 | 5.1% |
| LMT | 7.801 | $628.87 | 5.1% |
| GD | 12.805 | $380.81 | 5.0% |
| ADBE | 23.885 | $202.20 | 5.0% |
| KO | 51.268 | $93.24 | 4.9% |
| AAPL | 13.163 | $337.33 | 4.6% |
| COST | 3.868 | $1,051.37 | 4.2% |
| XOM | 22.033 | $163.73 | 3.7% |
| PFE | 108.962 | $26.41 | 3.0% |
| COP | 17.607 | $139.42 | 2.5% |
| MS | 14.063 | $163.47 | 2.4% |
| CL | 23.944 | $94.06 | 2.3% |
| LULU | 22.141 | $98.66 | 2.3% |
| MA | 3.032 | $663.60 | 2.1% |
| MSFT | 3.608 | $457.31 | 1.7% |
| MDLZ | 25.785 | $62.79 | 1.7% |
| NKE | 41.134 | $32.44 | 1.4% |
| WMT | 8.535 | $123.21 | 1.1% |
| RTX | 3.547 | $207.66 | 0.8% |
| AXP | 2.372 | $298.79 | 0.7% |
| UNP | 2.391 | $288.77 | 0.7% |
| BA | 4.139 | $158.98 | 0.7% |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, DUK 5.5%, SO 5.5%, PG 5.5%, NEE 5.0%, BRK-B 5.0%, COST 4.2%, KO 3.7%, LQD 3.5%, AAPL 3.3%, GD 3.2%, CL 2.3%, CVX 2.0%, MDLZ 1.7%, WMT 1.1%, LMT 0.9%, AXP 0.7%, NOC 0.3%, UNP 0.2%, PFE 0.0%
