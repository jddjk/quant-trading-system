# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `4158baa4526040b0`

**NAV: $95,930.53 (-4.07%)** | Cash $22.83

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.1% | -25.2% | 26.3% | -0.97 | -1.15 | -8.2% | -3.06 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.171 | $81.15 | 23.3% |
| LULU | 61.484 | $97.86 | 6.3% |
| ZS | 19.108 | $304.39 | 6.1% |
| ON | 80.091 | $66.52 | 5.6% |
| JPM | 16.719 | $308.22 | 5.4% |
| AXP | 16.754 | $301.47 | 5.3% |
| MS | 30.309 | $164.37 | 5.2% |
| NEE | 59.923 | $83.12 | 5.2% |
| SO | 52.731 | $93.27 | 5.1% |
| NKE | 148.664 | $32.47 | 5.0% |
| UNP | 16.494 | $291.18 | 5.0% |
| QBTS | 543.412 | $8.81 | 5.0% |
| DRN | 435.020 | $10.30 | 4.7% |
| ASTS | 169.680 | $25.19 | 4.5% |
| CURE | 23.905 | $152.83 | 3.8% |
| ADBE | 9.328 | $201.79 | 2.0% |
| MELI | 0.973 | $1,465.02 | 1.5% |
| SBUX | 11.161 | $107.37 | 1.2% |

## Orders queued for next open

SHY 22.0%, NKE 5.0%, LULU 5.0%, ON 5.0%, ZS 5.0%, MS 5.0%, ASTS 5.0%, QBTS 5.0%, AXP 5.0%, JPM 5.0%, MELI 5.0%, QCOM 5.0%, ADBE 5.0%, SBUX 5.0%, UBER 4.7%, DRN 4.4%, CURE 3.6%, MCHP 0.3%
