# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,966.61 (+1.97%)** | Cash $-18.70

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.0% | 15.1% | 21.6% | 0.73 | 1.10 | -8.5% | 1.77 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.629 | $81.11 | 21.9% |
| LULU | 61.782 | $97.78 | 5.9% |
| MELI | 3.892 | $1,493.68 | 5.7% |
| PANW | 10.997 | $507.71 | 5.5% |
| ON | 79.224 | $67.55 | 5.2% |
| ZS | 18.184 | $293.71 | 5.2% |
| CAT | 8.878 | $584.00 | 5.1% |
| NKE | 146.475 | $33.42 | 4.8% |
| VRTX | 9.181 | $522.24 | 4.7% |
| BKNG | 32.127 | $149.19 | 4.7% |
| QBTS | 528.498 | $8.99 | 4.7% |
| DRN | 435.744 | $10.73 | 4.6% |
| DE | 7.096 | $636.11 | 4.4% |
| ASTS | 169.962 | $26.47 | 4.4% |
| LMT | 6.912 | $627.32 | 4.3% |
| INTU | 14.230 | $277.85 | 3.9% |
| CURE | 23.945 | $155.45 | 3.7% |
| ISRG | 3.190 | $432.49 | 1.4% |

## Orders queued for next open

none
