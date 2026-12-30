# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $102,224.78 (+2.22%)** | Cash $-47.44

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.2% | 17.7% | 21.9% | 0.82 | 1.25 | -8.5% | 2.09 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.6% | 0.99 | 1.73 | -10.8% | 2.66 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.629 | $81.12 | 21.9% |
| LULU | 61.782 | $99.08 | 6.0% |
| MELI | 3.892 | $1,515.59 | 5.8% |
| PANW | 10.997 | $500.11 | 5.4% |
| ON | 79.224 | $69.19 | 5.4% |
| ZS | 18.184 | $289.85 | 5.2% |
| CAT | 8.878 | $586.31 | 5.1% |
| NKE | 146.475 | $33.69 | 4.8% |
| BKNG | 32.127 | $151.58 | 4.8% |
| DRN | 435.744 | $11.01 | 4.7% |
| VRTX | 9.181 | $522.51 | 4.7% |
| QBTS | 528.498 | $8.72 | 4.5% |
| DE | 7.096 | $639.28 | 4.4% |
| ASTS | 169.962 | $26.50 | 4.4% |
| LMT | 6.912 | $623.61 | 4.2% |
| INTU | 14.230 | $279.92 | 3.9% |
| CURE | 23.945 | $154.61 | 3.6% |
| ISRG | 3.190 | $436.40 | 1.4% |

## Orders queued for next open

none
