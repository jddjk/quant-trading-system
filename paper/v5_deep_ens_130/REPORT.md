# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `4158baa4526040b0`

**NAV: $102,094.70 (+2.09%)** | Cash $22.83

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.1% | 16.1% | 21.1% | 0.79 | 1.34 | -8.2% | 1.95 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.171 | $81.11 | 21.9% |
| LULU | 61.484 | $97.78 | 5.9% |
| ZS | 19.108 | $293.71 | 5.5% |
| ON | 80.091 | $67.55 | 5.3% |
| JPM | 16.719 | $311.19 | 5.1% |
| HON | 21.990 | $236.18 | 5.1% |
| AXP | 16.754 | $305.86 | 5.0% |
| MS | 30.309 | $166.79 | 5.0% |
| NEE | 59.923 | $84.15 | 4.9% |
| NKE | 148.664 | $33.42 | 4.9% |
| SO | 52.731 | $94.09 | 4.9% |
| QBTS | 543.412 | $8.99 | 4.8% |
| UNP | 16.494 | $293.47 | 4.7% |
| DRN | 435.020 | $10.73 | 4.6% |
| ASTS | 169.680 | $26.47 | 4.4% |
| CURE | 23.905 | $155.45 | 3.6% |
| ADBE | 9.328 | $205.01 | 1.9% |
| MELI | 0.973 | $1,493.68 | 1.4% |
| SBUX | 11.161 | $107.82 | 1.2% |

## Orders queued for next open

none
