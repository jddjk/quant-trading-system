# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `173012092387b825`

**NAV: $95,200.90 (-4.80%)** | Cash $-232.75

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -4.8% | -33.0% | 24.5% | -1.46 | -2.23 | -11.2% | -2.94 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 540.357 | $81.07 | 46.0% |
| CURE | 80.940 | $148.01 | 12.6% |
| ASTS | 219.713 | $30.12 | 7.0% |
| LULU | 58.178 | $91.71 | 5.6% |
| ZS | 18.111 | $282.74 | 5.4% |
| ON | 71.754 | $68.06 | 5.1% |
| HON | 21.172 | $229.11 | 5.1% |
| NEE | 56.795 | $83.04 | 5.0% |
| NKE | 142.543 | $32.62 | 4.9% |
| UNP | 8.263 | $284.78 | 2.5% |
| MS | 6.693 | $167.29 | 1.2% |

## Orders queued for next open

SHY 36.0%, DRN 13.4%, CURE 10.6%, LULU 5.6%, NKE 5.0%, ON 5.0%, ASTS 5.0%, HON 5.0%, QBTS 5.0%, ZS 5.0%, NEE 3.2%, MS 1.2%
