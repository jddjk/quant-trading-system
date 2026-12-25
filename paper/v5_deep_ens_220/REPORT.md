# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `173012092387b825`

**NAV: $95,809.63 (-4.19%)** | Cash $-432.81

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.2% | -28.6% | 24.2% | -1.24 | -1.86 | -11.2% | -2.56 |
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
| SHY | 423.459 | $81.08 | 35.8% |
| DRN | 1227.323 | $10.63 | 13.6% |
| CURE | 67.443 | $150.95 | 10.6% |
| LULU | 58.178 | $95.47 | 5.8% |
| ZS | 18.111 | $287.24 | 5.4% |
| ON | 71.754 | $69.32 | 5.2% |
| HON | 21.172 | $231.82 | 5.1% |
| NKE | 142.543 | $33.01 | 4.9% |
| QBTS | 511.043 | $8.97 | 4.8% |
| ASTS | 159.573 | $28.56 | 4.8% |
| NEE | 36.828 | $83.53 | 3.2% |
| MS | 6.693 | $167.72 | 1.2% |

## Orders queued for next open

none
