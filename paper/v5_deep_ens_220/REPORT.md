# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `173012092387b825`

**NAV: $96,300.68 (-3.70%)** | Cash $-351.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.7% | -23.8% | 23.3% | -1.03 | -1.51 | -11.2% | -2.12 |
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
| SHY | 423.459 | $81.11 | 35.7% |
| DRN | 1227.323 | $10.73 | 13.7% |
| CURE | 67.443 | $155.45 | 10.9% |
| LULU | 58.178 | $97.78 | 5.9% |
| ZS | 18.111 | $293.71 | 5.5% |
| HON | 21.172 | $236.18 | 5.2% |
| ON | 71.754 | $67.55 | 5.0% |
| NKE | 142.543 | $33.42 | 4.9% |
| QBTS | 511.043 | $8.99 | 4.8% |
| ASTS | 159.573 | $26.47 | 4.4% |
| NEE | 36.828 | $84.15 | 3.2% |
| MS | 6.693 | $166.79 | 1.2% |

## Orders queued for next open

none
