# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `173012092387b825`

**NAV: $96,519.98 (-3.48%)** | Cash $-432.81

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.5% | -23.1% | 23.6% | -0.98 | -1.45 | -11.2% | -2.06 |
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
| SHY | 423.459 | $81.12 | 35.6% |
| DRN | 1227.323 | $11.01 | 14.0% |
| CURE | 67.443 | $154.61 | 10.8% |
| LULU | 58.178 | $99.08 | 6.0% |
| ZS | 18.111 | $289.85 | 5.4% |
| HON | 21.172 | $234.90 | 5.2% |
| ON | 71.754 | $69.19 | 5.1% |
| NKE | 142.543 | $33.69 | 5.0% |
| QBTS | 511.043 | $8.72 | 4.6% |
| ASTS | 159.573 | $26.50 | 4.4% |
| NEE | 36.828 | $84.14 | 3.2% |
| MS | 6.693 | $167.95 | 1.2% |

## Orders queued for next open

none
