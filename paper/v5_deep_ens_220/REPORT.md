# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `173012092387b825`

**NAV: $94,572.88 (-5.43%)** | Cash $-232.75

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -5.4% | -38.4% | 24.9% | -1.67 | -2.53 | -11.2% | -3.43 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.7%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 540.357 | $81.11 | 46.3% |
| CURE | 80.940 | $145.20 | 12.4% |
| ASTS | 219.713 | $28.12 | 6.5% |
| LULU | 58.178 | $90.66 | 5.6% |
| ON | 71.754 | $71.80 | 5.4% |
| ZS | 18.111 | $284.45 | 5.4% |
| HON | 21.172 | $227.50 | 5.1% |
| NEE | 56.795 | $82.24 | 4.9% |
| NKE | 142.543 | $31.75 | 4.8% |
| UNP | 8.263 | $281.92 | 2.5% |
| MS | 6.693 | $168.21 | 1.2% |

## Orders queued for next open

none
