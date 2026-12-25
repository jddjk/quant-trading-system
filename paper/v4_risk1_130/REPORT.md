# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,992.06 (+1.99%)** | Cash $-47.44

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.0% | 16.8% | 22.5% | 0.79 | 1.21 | -8.5% | 1.98 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 275.629 | $81.08 | 21.9% |
| MELI | 3.892 | $1,517.36 | 5.8% |
| LULU | 61.782 | $95.47 | 5.8% |
| ON | 79.224 | $69.32 | 5.4% |
| PANW | 10.997 | $496.60 | 5.4% |
| ZS | 18.184 | $287.24 | 5.1% |
| CAT | 8.878 | $586.40 | 5.1% |
| BKNG | 32.127 | $151.22 | 4.8% |
| ASTS | 169.962 | $28.56 | 4.8% |
| NKE | 146.475 | $33.01 | 4.7% |
| VRTX | 9.181 | $522.31 | 4.7% |
| QBTS | 528.498 | $8.97 | 4.6% |
| DRN | 435.744 | $10.63 | 4.5% |
| DE | 7.096 | $638.08 | 4.4% |
| LMT | 6.912 | $620.56 | 4.2% |
| INTU | 14.230 | $279.00 | 3.9% |
| CURE | 23.945 | $150.95 | 3.5% |
| ISRG | 3.190 | $436.00 | 1.4% |

## Orders queued for next open

none
