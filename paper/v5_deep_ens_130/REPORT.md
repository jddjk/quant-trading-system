# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `4158baa4526040b0`

**NAV: $102,479.35 (+2.48%)** | Cash $-5.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.5% | 20.6% | 21.7% | 0.93 | 1.66 | -8.2% | 2.50 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.171 | $81.13 | 21.8% |
| LULU | 61.484 | $96.18 | 5.8% |
| ZS | 19.108 | $289.42 | 5.4% |
| ON | 80.091 | $68.99 | 5.4% |
| JPM | 16.719 | $311.50 | 5.1% |
| HON | 21.990 | $234.48 | 5.0% |
| AXP | 16.754 | $306.66 | 5.0% |
| MS | 30.309 | $168.66 | 5.0% |
| NEE | 59.923 | $83.95 | 4.9% |
| QBTS | 543.412 | $9.18 | 4.9% |
| SO | 52.731 | $94.38 | 4.9% |
| NKE | 148.664 | $33.29 | 4.8% |
| DRN | 435.020 | $11.01 | 4.7% |
| UNP | 16.494 | $290.10 | 4.7% |
| ASTS | 169.680 | $27.83 | 4.6% |
| CURE | 23.905 | $154.97 | 3.6% |
| ADBE | 9.328 | $209.30 | 1.9% |
| MELI | 0.973 | $1,529.80 | 1.5% |
| SBUX | 11.161 | $106.66 | 1.2% |

## Orders queued for next open

none
