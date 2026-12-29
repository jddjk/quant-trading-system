# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 34 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $92,149.12 (-7.85%)** | Cash $360.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -7.9% | -46.4% | 17.6% | -3.41 | -3.62 | -11.2% | -4.14 |
| SPY | -1.6% | -11.3% | 25.3% | -0.36 | -0.54 | -9.4% | -1.20 |
| QQQ | 0.1% | 0.6% | 36.9% | 0.18 | 0.29 | -11.9% | 0.05 |
| 60/40 | -1.1% | -8.2% | 13.8% | -0.56 | -0.89 | -5.3% | -1.56 |
| EW universe | 0.2% | 1.2% | 27.8% | 0.16 | 0.26 | -10.9% | 0.11 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 113.272 | $81.12 | 10.0% |
| LULU | 54.522 | $99.08 | 5.9% |
| CRM | 32.079 | $156.03 | 5.4% |
| MELI | 3.112 | $1,515.59 | 5.1% |
| NOW | 56.763 | $79.62 | 4.9% |
| INTU | 15.890 | $279.92 | 4.8% |
| FTNT | 21.030 | $202.79 | 4.6% |
| NKE | 126.410 | $33.69 | 4.6% |
| SBUX | 39.427 | $107.89 | 4.6% |
| ON | 61.466 | $69.19 | 4.6% |
| ZS | 14.588 | $289.85 | 4.6% |
| HON | 17.977 | $234.90 | 4.6% |
| JPM | 13.395 | $311.42 | 4.5% |
| ADBE | 20.126 | $207.25 | 4.5% |
| BAC | 88.222 | $47.23 | 4.5% |
| DDOG | 21.267 | $194.53 | 4.5% |
| UBER | 67.732 | $60.86 | 4.5% |
| QBTS | 442.909 | $8.72 | 4.2% |
| IONQ | 128.095 | $29.57 | 4.1% |
| RGTI | 367.973 | $10.23 | 4.1% |
| ISRG | 1.935 | $436.40 | 0.9% |

## Orders queued for next open

none
