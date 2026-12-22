# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `4158baa4526040b0`

**NAV: $102,213.39 (+2.21%)** | Cash $71.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.2% | 20.2% | 22.5% | 0.93 | 1.65 | -8.2% | 2.45 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.7%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 309.327 | $81.05 | 24.5% |
| ASTS | 232.198 | $32.83 | 7.5% |
| ON | 80.091 | $71.07 | 5.6% |
| LULU | 61.484 | $89.94 | 5.4% |
| ZS | 19.108 | $286.19 | 5.4% |
| JPM | 16.719 | $305.93 | 5.0% |
| MS | 30.309 | $168.40 | 5.0% |
| HON | 21.990 | $229.60 | 4.9% |
| NEE | 59.923 | $82.23 | 4.8% |
| VRTX | 9.333 | $524.14 | 4.8% |
| SO | 52.731 | $92.14 | 4.8% |
| NKE | 148.664 | $32.39 | 4.7% |
| UNP | 16.494 | $282.65 | 4.6% |
| CURE | 28.513 | $147.00 | 4.1% |
| TMO | 4.568 | $721.57 | 3.2% |
| COP | 23.064 | $132.37 | 3.0% |
| QBTS | 198.525 | $10.49 | 2.0% |
| PFE | 22.697 | $26.11 | 0.6% |
| AMGN | 0.253 | $470.13 | 0.1% |

## Orders queued for next open

none
