# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `4158baa4526040b0`

**NAV: $97,333.26 (-2.67%)** | Cash $71.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.7% | -22.3% | 21.7% | -1.10 | -1.88 | -8.2% | -2.71 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.3%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 309.327 | $81.50 | 25.9% |
| LULU | 61.484 | $90.50 | 5.7% |
| ASTS | 232.198 | $23.02 | 5.5% |
| ON | 80.091 | $64.65 | 5.3% |
| ZS | 19.108 | $262.15 | 5.1% |
| NKE | 148.664 | $33.59 | 5.1% |
| MS | 30.309 | $161.36 | 5.0% |
| JPM | 16.719 | $292.01 | 5.0% |
| VRTX | 9.333 | $516.94 | 5.0% |
| NEE | 59.923 | $80.09 | 4.9% |
| SO | 52.731 | $90.74 | 4.9% |
| HON | 21.990 | $215.94 | 4.9% |
| UNP | 16.494 | $275.75 | 4.7% |
| CURE | 28.513 | $141.04 | 4.1% |
| TMO | 4.568 | $698.45 | 3.3% |
| COP | 23.064 | $123.54 | 2.9% |
| QBTS | 198.525 | $8.69 | 1.8% |
| PFE | 22.697 | $25.50 | 0.6% |
| AMGN | 0.253 | $466.91 | 0.1% |

## Orders queued for next open

none
