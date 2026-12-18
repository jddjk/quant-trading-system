# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `173012092387b825`

**NAV: $94,035.98 (-5.96%)** | Cash $-232.75

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.0% | -42.5% | 25.3% | -2.02 | -3.09 | -11.2% | -3.80 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.7%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 540.357 | $81.36 | 46.8% |
| CURE | 80.940 | $144.58 | 12.4% |
| ASTS | 219.713 | $25.96 | 6.1% |
| LULU | 58.178 | $92.37 | 5.7% |
| ON | 71.754 | $70.80 | 5.4% |
| ZS | 18.111 | $268.91 | 5.2% |
| NKE | 142.543 | $34.01 | 5.2% |
| HON | 21.172 | $221.11 | 5.0% |
| NEE | 56.795 | $81.33 | 4.9% |
| UNP | 8.263 | $278.78 | 2.4% |
| MS | 6.693 | $167.80 | 1.2% |

## Orders queued for next open

none
