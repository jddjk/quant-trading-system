# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 35 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $92,446.34 (-7.55%)** | Cash $360.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -7.6% | -44.1% | 17.4% | -3.21 | -3.37 | -11.2% | -3.93 |
| SPY | -1.9% | -13.0% | 24.9% | -0.44 | -0.67 | -9.4% | -1.39 |
| QQQ | -0.5% | -3.7% | 36.4% | 0.06 | 0.10 | -11.9% | -0.31 |
| 60/40 | -1.4% | -9.9% | 13.6% | -0.69 | -1.11 | -5.3% | -1.88 |
| EW universe | 0.0% | 0.2% | 26.7% | 0.12 | 0.20 | -10.7% | 0.02 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 113.272 | $81.11 | 9.9% |
| LULU | 54.522 | $97.78 | 5.8% |
| CRM | 32.079 | $156.29 | 5.4% |
| MELI | 3.112 | $1,493.68 | 5.0% |
| NOW | 56.763 | $80.25 | 4.9% |
| INTU | 15.890 | $277.85 | 4.8% |
| FTNT | 21.030 | $208.01 | 4.7% |
| ZS | 14.588 | $293.71 | 4.6% |
| SBUX | 39.427 | $107.82 | 4.6% |
| HON | 17.977 | $236.18 | 4.6% |
| NKE | 126.410 | $33.42 | 4.6% |
| JPM | 13.395 | $311.19 | 4.5% |
| BAC | 88.222 | $47.19 | 4.5% |
| ON | 61.466 | $67.55 | 4.5% |
| DDOG | 21.267 | $195.04 | 4.5% |
| ADBE | 20.126 | $205.01 | 4.5% |
| IONQ | 128.095 | $32.05 | 4.4% |
| UBER | 67.732 | $58.86 | 4.3% |
| QBTS | 442.909 | $8.99 | 4.3% |
| RGTI | 367.973 | $10.56 | 4.2% |
| ISRG | 1.935 | $432.49 | 0.9% |

## Orders queued for next open

none
