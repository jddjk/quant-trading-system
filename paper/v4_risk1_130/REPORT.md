# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,156.00 (+1.16%)** | Cash $-18.70

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.2% | 8.4% | 21.4% | 0.45 | 0.69 | -8.5% | 0.99 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.629 | $81.15 | 22.1% |
| LULU | 61.782 | $97.86 | 6.0% |
| PANW | 10.997 | $522.92 | 5.7% |
| MELI | 3.892 | $1,465.02 | 5.6% |
| ZS | 18.184 | $304.39 | 5.5% |
| ON | 79.224 | $66.52 | 5.2% |
| CAT | 8.878 | $574.12 | 5.0% |
| NKE | 146.475 | $32.47 | 4.7% |
| VRTX | 9.181 | $513.85 | 4.7% |
| BKNG | 32.127 | $146.78 | 4.7% |
| QBTS | 528.498 | $8.81 | 4.6% |
| DRN | 435.744 | $10.30 | 4.4% |
| DE | 7.096 | $627.68 | 4.4% |
| LMT | 6.912 | $634.31 | 4.3% |
| ASTS | 169.962 | $25.19 | 4.2% |
| INTU | 14.230 | $275.70 | 3.9% |
| CURE | 23.945 | $152.83 | 3.6% |
| ISRG | 3.190 | $429.76 | 1.4% |

## Orders queued for next open

SHY 22.0%, ASTS 5.5%, LULU 5.0%, MELI 5.0%, VRTX 5.0%, NKE 5.0%, ON 5.0%, ZS 5.0%, QBTS 5.0%, CAT 5.0%, TMO 5.0%, BKNG 5.0%, ISRG 5.0%, DE 4.4%, DRN 4.4%, CURE 3.6%, GILD 2.0%, SBUX 1.6%, REGN 1.4%
