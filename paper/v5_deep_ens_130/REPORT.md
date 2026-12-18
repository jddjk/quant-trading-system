# Paper account: `v5_deep_ens_130`

Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `4158baa4526040b0`

**NAV: $99,893.05 (-0.11%)** | Cash $71.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.1% | -1.0% | 22.8% | 0.07 | 0.13 | -8.2% | -0.12 |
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
| SHY | 309.327 | $81.36 | 25.2% |
| ASTS | 232.198 | $25.96 | 6.0% |
| LULU | 61.484 | $92.37 | 5.7% |
| ON | 80.091 | $70.80 | 5.7% |
| ZS | 19.108 | $268.91 | 5.1% |
| MS | 30.309 | $167.80 | 5.1% |
| NKE | 148.664 | $34.01 | 5.1% |
| JPM | 16.719 | $300.90 | 5.0% |
| VRTX | 9.333 | $528.35 | 4.9% |
| NEE | 59.923 | $81.33 | 4.9% |
| HON | 21.990 | $221.11 | 4.9% |
| SO | 52.731 | $91.70 | 4.8% |
| UNP | 16.494 | $278.78 | 4.6% |
| CURE | 28.513 | $144.58 | 4.1% |
| TMO | 4.568 | $712.05 | 3.3% |
| COP | 23.064 | $127.07 | 2.9% |
| QBTS | 198.525 | $9.32 | 1.9% |
| PFE | 22.697 | $26.01 | 0.6% |
| AMGN | 0.253 | $471.95 | 0.1% |

## Orders queued for next open

none
