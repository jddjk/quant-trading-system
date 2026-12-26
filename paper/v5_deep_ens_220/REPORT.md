# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `173012092387b825`

**NAV: $96,736.79 (-3.26%)** | Cash $-432.81

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.3% | -22.4% | 24.0% | -0.93 | -1.38 | -11.2% | -2.00 |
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
| SHY | 423.459 | $81.13 | 35.5% |
| DRN | 1227.323 | $11.01 | 14.0% |
| CURE | 67.443 | $154.97 | 10.8% |
| LULU | 58.178 | $96.18 | 5.8% |
| ZS | 18.111 | $289.42 | 5.4% |
| HON | 21.172 | $234.48 | 5.1% |
| ON | 71.754 | $68.99 | 5.1% |
| NKE | 142.543 | $33.29 | 4.9% |
| QBTS | 511.043 | $9.18 | 4.8% |
| ASTS | 159.573 | $27.83 | 4.6% |
| NEE | 36.828 | $83.95 | 3.2% |
| MS | 6.693 | $168.66 | 1.2% |

## Orders queued for next open

none
