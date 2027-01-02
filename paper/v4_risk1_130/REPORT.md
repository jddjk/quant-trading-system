# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $100,319.21 (+0.32%)** | Cash $1,064.86

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.3% | 2.2% | 21.3% | 0.27 | 0.42 | -8.5% | 0.26 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.629 | $80.92 | 22.2% |
| ASTS | 222.221 | $24.83 | 5.5% |
| ON | 79.224 | $65.46 | 5.2% |
| LULU | 51.997 | $98.66 | 5.1% |
| MELI | 3.447 | $1,478.85 | 5.1% |
| ISRG | 11.725 | $430.44 | 5.0% |
| CAT | 8.878 | $567.74 | 5.0% |
| TMO | 6.970 | $720.36 | 5.0% |
| ZS | 16.501 | $301.12 | 5.0% |
| NKE | 146.475 | $32.44 | 4.7% |
| VRTX | 9.181 | $512.51 | 4.7% |
| BKNG | 32.127 | $145.33 | 4.7% |
| QBTS | 528.498 | $8.45 | 4.5% |
| DE | 7.096 | $615.51 | 4.4% |
| DRN | 435.744 | $9.88 | 4.3% |
| CURE | 23.945 | $150.27 | 3.6% |
| GILD | 12.370 | $163.84 | 2.0% |
| SBUX | 15.351 | $105.71 | 1.6% |
| REGN | 1.392 | $1,026.73 | 1.4% |

## Orders queued for next open

SHY 26.0%, REGN 6.2%, LULU 5.0%, ZS 5.0%, MELI 5.0%, ASTS 5.0%, NKE 5.0%, ON 5.0%, QBTS 5.0%, GILD 5.0%, TMO 5.0%, NEE 5.0%, VRTX 4.7%, BKNG 4.7%, CURE 4.0%, COP 2.8%, SBUX 1.6%, ISRG 0.1%
