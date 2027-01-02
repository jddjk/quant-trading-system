# Paper account: `v5_deep_ens_220`

HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `173012092387b825`

**NAV: $93,961.83 (-6.04%)** | Cash $32.30

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.0% | -34.6% | 23.0% | -1.63 | -2.47 | -11.2% | -3.09 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.8%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 423.459 | $80.92 | 36.5% |
| DRN | 1227.323 | $9.88 | 12.9% |
| CURE | 67.443 | $150.27 | 10.8% |
| LULU | 48.820 | $98.66 | 5.1% |
| HON | 21.172 | $227.27 | 5.1% |
| ON | 71.754 | $65.46 | 5.0% |
| ASTS | 189.098 | $24.83 | 5.0% |
| ZS | 15.493 | $301.12 | 5.0% |
| NKE | 142.543 | $32.44 | 4.9% |
| QBTS | 511.043 | $8.45 | 4.6% |
| MELI | 2.489 | $1,478.85 | 3.9% |
| MS | 6.693 | $163.47 | 1.2% |

## Orders queued for next open

SHY 48.0%, CURE 12.0%, NKE 5.0%, LULU 5.0%, ON 5.0%, ZS 5.0%, ASTS 5.0%, QBTS 5.0%, HON 5.0%, MELI 3.9%, MS 1.1%
