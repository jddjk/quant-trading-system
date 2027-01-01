# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 36 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $88,211.54 (-11.79%)** | Cash $360.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -11.8% | -59.5% | 20.8% | -4.20 | -4.18 | -13.2% | -4.50 |
| SPY | -2.8% | -18.2% | 24.6% | -0.70 | -1.08 | -9.4% | -1.94 |
| QQQ | -1.3% | -8.7% | 35.9% | -0.10 | -0.16 | -11.9% | -0.73 |
| 60/40 | -1.9% | -13.0% | 13.4% | -0.98 | -1.58 | -5.3% | -2.48 |
| EW universe | -0.7% | -4.9% | 26.9% | -0.08 | -0.13 | -10.8% | -0.45 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 113.272 | $81.15 | 10.4% |
| LULU | 54.522 | $97.86 | 6.0% |
| CRM | 32.079 | $152.95 | 5.6% |
| NOW | 56.763 | $81.02 | 5.2% |
| MELI | 3.112 | $1,465.02 | 5.2% |
| FTNT | 21.030 | $214.82 | 5.1% |
| ZS | 14.588 | $304.39 | 5.0% |
| INTU | 15.890 | $275.70 | 5.0% |
| IONQ | 128.095 | $33.92 | 4.9% |
| DDOG | 21.267 | $202.44 | 4.9% |
| SBUX | 39.427 | $107.37 | 4.8% |
| JPM | 13.395 | $308.22 | 4.7% |
| BAC | 88.222 | $46.70 | 4.7% |
| NKE | 126.410 | $32.47 | 4.7% |
| ON | 61.466 | $66.52 | 4.6% |
| ADBE | 20.126 | $201.79 | 4.6% |
| UBER | 67.732 | $58.27 | 4.5% |
| QBTS | 442.909 | $8.81 | 4.4% |
| RGTI | 367.973 | $10.47 | 4.4% |
| ISRG | 1.935 | $429.76 | 0.9% |

## Orders queued for next open

SHY 10.0%, ISRG 5.6%, NKE 5.4%, ON 5.4%, ASTS 5.4%, RKLB 5.2%, INTU 5.1%, MELI 5.1%, CRM 5.0%, ZS 4.5%, LULU 4.5%, DDOG 4.5%, RGTI 4.5%, IONQ 4.5%, QBTS 4.5%, NOW 4.5%, UBER 4.5%, BA 4.5%, ADBE 4.5%, FTNT 2.8%
