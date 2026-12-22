# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `173012092387b825`

**NAV: $95,800.67 (-4.20%)** | Cash $-232.75

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.2% | -30.3% | 24.9% | -1.28 | -1.93 | -11.2% | -2.70 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.7%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 540.357 | $81.05 | 45.7% |
| CURE | 80.940 | $147.00 | 12.4% |
| ASTS | 219.713 | $32.83 | 7.5% |
| LULU | 58.178 | $89.94 | 5.5% |
| ZS | 18.111 | $286.19 | 5.4% |
| ON | 71.754 | $71.07 | 5.3% |
| HON | 21.172 | $229.60 | 5.1% |
| NEE | 56.795 | $82.23 | 4.9% |
| NKE | 142.543 | $32.39 | 4.8% |
| UNP | 8.263 | $282.65 | 2.4% |
| MS | 6.693 | $168.40 | 1.2% |

## Orders queued for next open

none
