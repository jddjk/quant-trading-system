# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `4158baa4526040b0`

**NAV: $100,837.42 (+0.84%)** | Cash $71.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.8% | 7.5% | 22.6% | 0.54 | 0.97 | -8.2% | 0.91 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.7%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 309.327 | $81.11 | 24.9% |
| ASTS | 232.198 | $28.12 | 6.5% |
| ON | 80.091 | $71.80 | 5.7% |
| LULU | 61.484 | $90.66 | 5.5% |
| ZS | 19.108 | $284.45 | 5.4% |
| MS | 30.309 | $168.21 | 5.1% |
| JPM | 16.719 | $304.23 | 5.0% |
| HON | 21.990 | $227.50 | 5.0% |
| NEE | 59.923 | $82.24 | 4.9% |
| VRTX | 9.333 | $524.96 | 4.9% |
| SO | 52.731 | $91.78 | 4.8% |
| NKE | 148.664 | $31.75 | 4.7% |
| UNP | 16.494 | $281.92 | 4.6% |
| CURE | 28.513 | $145.20 | 4.1% |
| TMO | 4.568 | $712.39 | 3.2% |
| COP | 23.064 | $129.81 | 3.0% |
| QBTS | 198.525 | $10.42 | 2.1% |
| PFE | 22.697 | $25.79 | 0.6% |
| AMGN | 0.253 | $475.54 | 0.1% |

## Orders queued for next open

none
