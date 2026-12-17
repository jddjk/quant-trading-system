# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `173012092387b825`

**NAV: $92,198.75 (-7.80%)** | Cash $-232.75

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -7.8% | -53.1% | 24.8% | -2.94 | -4.41 | -11.2% | -4.75 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.3%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 540.357 | $81.50 | 47.8% |
| CURE | 80.940 | $141.04 | 12.4% |
| LULU | 58.178 | $90.50 | 5.7% |
| ASTS | 219.713 | $23.02 | 5.5% |
| NKE | 142.543 | $33.59 | 5.2% |
| ZS | 18.111 | $262.15 | 5.1% |
| ON | 71.754 | $64.65 | 5.0% |
| HON | 21.172 | $215.94 | 5.0% |
| NEE | 56.795 | $80.09 | 4.9% |
| UNP | 8.263 | $275.75 | 2.5% |
| MS | 6.693 | $161.36 | 1.2% |

## Orders queued for next open

none
