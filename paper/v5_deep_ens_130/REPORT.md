# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `4158baa4526040b0`

**NAV: $102,285.40 (+2.29%)** | Cash $-5.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.3% | 18.2% | 21.4% | 0.86 | 1.49 | -8.2% | 2.21 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.8% | 0.98 | 1.72 | -10.9% | 2.64 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.171 | $81.12 | 21.8% |
| LULU | 61.484 | $99.08 | 6.0% |
| ON | 80.091 | $69.19 | 5.4% |
| ZS | 19.108 | $289.85 | 5.4% |
| JPM | 16.719 | $311.42 | 5.1% |
| HON | 21.990 | $234.90 | 5.0% |
| AXP | 16.754 | $306.86 | 5.0% |
| MS | 30.309 | $167.95 | 5.0% |
| NEE | 59.923 | $84.14 | 4.9% |
| NKE | 148.664 | $33.69 | 4.9% |
| SO | 52.731 | $94.43 | 4.9% |
| UNP | 16.494 | $292.92 | 4.7% |
| DRN | 435.020 | $11.01 | 4.7% |
| QBTS | 543.412 | $8.72 | 4.6% |
| ASTS | 169.680 | $26.50 | 4.4% |
| CURE | 23.905 | $154.61 | 3.6% |
| ADBE | 9.328 | $207.25 | 1.9% |
| MELI | 0.973 | $1,515.59 | 1.4% |
| SBUX | 11.161 | $107.89 | 1.2% |

## Orders queued for next open

none
