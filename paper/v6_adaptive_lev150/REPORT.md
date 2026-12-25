# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 32 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $91,847.09 (-8.15%)** | Cash $360.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -8.2% | -49.9% | 17.8% | -3.72 | -3.88 | -11.2% | -4.45 |
| SPY | -2.1% | -15.9% | 26.0% | -0.53 | -0.81 | -9.4% | -1.69 |
| QQQ | -0.1% | -1.1% | 38.1% | 0.15 | 0.25 | -11.9% | -0.09 |
| 60/40 | -1.4% | -11.1% | 14.1% | -0.73 | -1.19 | -5.3% | -2.11 |
| EW universe | -0.2% | -1.9% | 28.4% | 0.06 | 0.12 | -10.8% | -0.18 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 113.272 | $81.08 | 10.0% |
| LULU | 54.522 | $95.47 | 5.7% |
| CRM | 32.079 | $153.80 | 5.4% |
| MELI | 3.112 | $1,517.36 | 5.1% |
| INTU | 15.890 | $279.00 | 4.8% |
| NOW | 56.763 | $78.08 | 4.8% |
| ON | 61.466 | $69.32 | 4.6% |
| FTNT | 21.030 | $199.41 | 4.6% |
| ZS | 14.588 | $287.24 | 4.6% |
| NKE | 126.410 | $33.01 | 4.5% |
| HON | 17.977 | $231.82 | 4.5% |
| SBUX | 39.427 | $105.40 | 4.5% |
| DDOG | 21.267 | $195.20 | 4.5% |
| UBER | 67.732 | $61.22 | 4.5% |
| JPM | 13.395 | $308.99 | 4.5% |
| BAC | 88.222 | $46.89 | 4.5% |
| ADBE | 20.126 | $205.06 | 4.5% |
| IONQ | 128.095 | $31.21 | 4.4% |
| QBTS | 442.909 | $8.97 | 4.3% |
| RGTI | 367.973 | $10.66 | 4.3% |
| ISRG | 1.935 | $436.00 | 0.9% |

## Orders queued for next open

none
