# Paper account: `v6_adaptive_lev150`

As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 37 | **Fingerprint:** `521b3c3d1368e3bc`

**NAV: $91,532.84 (-8.47%)** | Cash $293.61

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -8.5% | -46.2% | 17.0% | -3.42 | -3.62 | -11.2% | -4.11 |
| SPY | -3.6% | -22.5% | 24.4% | -0.85 | -1.32 | -9.4% | -2.40 |
| QQQ | -2.3% | -15.1% | 35.5% | -0.25 | -0.41 | -11.9% | -1.27 |
| 60/40 | -2.8% | -18.1% | 13.4% | -1.27 | -2.10 | -5.3% | -3.45 |
| EW universe | -1.6% | -10.5% | 26.6% | -0.24 | -0.39 | -10.8% | -0.98 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 113.272 | $80.92 | 10.0% |
| ISRG | 12.225 | $430.44 | 5.7% |
| NKE | 153.862 | $32.44 | 5.5% |
| ASTS | 197.353 | $24.83 | 5.4% |
| CRM | 32.079 | $152.53 | 5.3% |
| ON | 74.624 | $65.46 | 5.3% |
| RKLB | 90.383 | $51.95 | 5.1% |
| NOW | 56.763 | $81.63 | 5.1% |
| MELI | 3.112 | $1,478.85 | 5.0% |
| ZS | 14.588 | $301.12 | 4.8% |
| INTU | 15.890 | $274.99 | 4.8% |
| DDOG | 21.267 | $200.73 | 4.7% |
| LULU | 42.734 | $98.66 | 4.6% |
| IONQ | 128.095 | $32.49 | 4.5% |
| BA | 25.987 | $158.98 | 4.5% |
| ADBE | 20.126 | $202.20 | 4.4% |
| UBER | 67.732 | $58.37 | 4.3% |
| QBTS | 442.909 | $8.45 | 4.1% |
| RGTI | 367.973 | $9.90 | 4.0% |
| FTNT | 10.583 | $213.67 | 2.5% |

## Orders queued for next open

SHY 10.0%, ZS 6.7%, ON 5.6%, ISRG 5.6%, ASTS 5.5%, RKLB 5.4%, INTU 5.1%, MELI 5.1%, RGTI 4.5%, QBTS 4.5%, IONQ 4.5%, DDOG 4.5%, LULU 4.5%, NKE 4.5%, NOW 4.5%, QCOM 4.5%, UBER 4.5%, BA 4.5%, ADBE 4.5%, CRM 1.4%
