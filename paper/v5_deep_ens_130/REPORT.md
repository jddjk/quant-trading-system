# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `4158baa4526040b0`

**NAV: $101,751.96 (+1.75%)** | Cash $-5.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.8% | 14.7% | 22.0% | 0.72 | 1.30 | -8.2% | 1.78 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.171 | $81.08 | 21.9% |
| LULU | 61.484 | $95.47 | 5.8% |
| ON | 80.091 | $69.32 | 5.5% |
| ZS | 19.108 | $287.24 | 5.4% |
| JPM | 16.719 | $308.99 | 5.1% |
| HON | 21.990 | $231.82 | 5.0% |
| MS | 30.309 | $167.72 | 5.0% |
| AXP | 16.754 | $302.54 | 5.0% |
| NEE | 59.923 | $83.53 | 4.9% |
| SO | 52.731 | $93.43 | 4.8% |
| NKE | 148.664 | $33.01 | 4.8% |
| QBTS | 543.412 | $8.97 | 4.8% |
| ASTS | 169.680 | $28.56 | 4.8% |
| UNP | 16.494 | $288.90 | 4.7% |
| DRN | 435.020 | $10.63 | 4.5% |
| CURE | 23.905 | $150.95 | 3.5% |
| ADBE | 9.328 | $205.06 | 1.9% |
| MELI | 0.973 | $1,517.36 | 1.5% |
| SBUX | 11.161 | $105.40 | 1.2% |

## Orders queued for next open

none
