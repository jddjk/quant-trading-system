# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `173012092387b825`

**NAV: $90,251.15 (-9.75%)** | Cash $-351.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -9.7% | -51.2% | 28.2% | -2.38 | -2.85 | -13.0% | -3.95 |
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
| SHY | 423.459 | $81.15 | 38.1% |
| DRN | 1227.323 | $10.30 | 14.0% |
| CURE | 67.443 | $152.83 | 11.4% |
| LULU | 58.178 | $97.86 | 6.3% |
| ZS | 18.111 | $304.39 | 6.1% |
| ON | 71.754 | $66.52 | 5.3% |
| NKE | 142.543 | $32.47 | 5.1% |
| QBTS | 511.043 | $8.81 | 5.0% |
| ASTS | 159.573 | $25.19 | 4.5% |
| NEE | 36.828 | $83.12 | 3.4% |
| MS | 6.693 | $164.37 | 1.2% |

## Orders queued for next open

SHY 36.0%, DRN 13.1%, CURE 10.9%, NKE 5.0%, LULU 5.0%, ON 5.0%, ZS 5.0%, ASTS 5.0%, QBTS 5.0%, MELI 5.0%, MS 4.5%, QCOM 0.5%
