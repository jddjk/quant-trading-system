# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 33 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $92,786.74 (-7.21%)** | Cash $360.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -7.2% | -44.5% | 17.9% | -3.18 | -3.32 | -11.2% | -3.97 |
| SPY | -1.3% | -10.0% | 25.7% | -0.30 | -0.46 | -9.4% | -1.07 |
| QQQ | 0.4% | 3.1% | 37.5% | 0.24 | 0.40 | -11.9% | 0.27 |
| 60/40 | -1.0% | -7.5% | 14.0% | -0.50 | -0.81 | -5.3% | -1.42 |
| EW universe | 0.3% | 2.8% | 28.0% | 0.20 | 0.36 | -10.8% | 0.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 113.272 | $81.13 | 9.9% |
| LULU | 54.522 | $96.18 | 5.7% |
| CRM | 32.079 | $156.67 | 5.4% |
| MELI | 3.112 | $1,529.80 | 5.1% |
| NOW | 56.763 | $80.26 | 4.9% |
| INTU | 15.890 | $284.41 | 4.9% |
| FTNT | 21.030 | $202.14 | 4.6% |
| ON | 61.466 | $68.99 | 4.6% |
| ZS | 14.588 | $289.42 | 4.6% |
| HON | 17.977 | $234.48 | 4.5% |
| ADBE | 20.126 | $209.30 | 4.5% |
| NKE | 126.410 | $33.29 | 4.5% |
| SBUX | 39.427 | $106.66 | 4.5% |
| BAC | 88.222 | $47.45 | 4.5% |
| DDOG | 21.267 | $196.83 | 4.5% |
| UBER | 67.732 | $61.67 | 4.5% |
| JPM | 13.395 | $311.50 | 4.5% |
| QBTS | 442.909 | $9.18 | 4.4% |
| IONQ | 128.095 | $31.02 | 4.3% |
| RGTI | 367.973 | $10.78 | 4.3% |
| ISRG | 1.935 | $438.28 | 0.9% |

## Orders queued for next open

none
