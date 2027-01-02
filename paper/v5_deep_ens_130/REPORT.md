# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `4158baa4526040b0`

**NAV: $100,097.51 (+0.10%)** | Cash $235.12

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.1% | 0.7% | 20.8% | 0.21 | 0.36 | -8.2% | 0.08 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.171 | $80.92 | 22.2% |
| ON | 80.091 | $65.46 | 5.2% |
| LULU | 51.883 | $98.66 | 5.1% |
| JPM | 16.719 | $305.29 | 5.1% |
| MELI | 3.440 | $1,478.85 | 5.1% |
| ADBE | 24.972 | $202.20 | 5.0% |
| AXP | 16.754 | $298.79 | 5.0% |
| HON | 21.990 | $227.27 | 5.0% |
| ASTS | 200.962 | $24.83 | 5.0% |
| QCOM | 31.471 | $158.28 | 5.0% |
| ZS | 16.465 | $301.12 | 5.0% |
| MS | 30.309 | $163.47 | 4.9% |
| NKE | 148.664 | $32.44 | 4.8% |
| QBTS | 543.412 | $8.45 | 4.6% |
| DRN | 435.020 | $9.88 | 4.3% |
| CURE | 23.905 | $150.27 | 3.6% |
| UBER | 49.967 | $58.37 | 2.9% |
| SBUX | 17.833 | $105.71 | 1.9% |

## Orders queued for next open

SHY 26.0%, LULU 5.0%, NKE 5.0%, ON 5.0%, AXP 5.0%, ZS 5.0%, ASTS 5.0%, MELI 5.0%, QBTS 5.0%, HON 5.0%, ADBE 5.0%, JPM 5.0%, MS 5.0%, QCOM 5.0%, CURE 4.0%, UBER 2.9%, MCHP 2.1%
