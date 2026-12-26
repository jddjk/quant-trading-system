# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $102,694.56 (+2.69%)** | Cash $-47.44

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.7% | 22.5% | 22.2% | 0.98 | 1.50 | -8.5% | 2.65 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.629 | $81.13 | 21.8% |
| MELI | 3.892 | $1,529.80 | 5.8% |
| LULU | 61.782 | $96.18 | 5.8% |
| PANW | 10.997 | $500.95 | 5.4% |
| ON | 79.224 | $68.99 | 5.3% |
| ZS | 18.184 | $289.42 | 5.1% |
| CAT | 8.878 | $588.78 | 5.1% |
| BKNG | 32.127 | $153.00 | 4.8% |
| NKE | 146.475 | $33.29 | 4.7% |
| QBTS | 528.498 | $9.18 | 4.7% |
| VRTX | 9.181 | $525.41 | 4.7% |
| DRN | 435.744 | $11.01 | 4.7% |
| ASTS | 169.962 | $27.83 | 4.6% |
| DE | 7.096 | $641.24 | 4.4% |
| LMT | 6.912 | $624.79 | 4.2% |
| INTU | 14.230 | $284.41 | 3.9% |
| CURE | 23.945 | $154.97 | 3.6% |
| ISRG | 3.190 | $438.28 | 1.4% |

## Orders queued for next open

none
