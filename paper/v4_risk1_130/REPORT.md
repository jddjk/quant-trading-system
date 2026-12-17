# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $96,994.11 (-3.01%)** | Cash $514.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -3.0% | -24.8% | 21.6% | -1.24 | -1.77 | -8.5% | -2.92 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.3%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 308.731 | $81.50 | 25.9% |
| MELI | 3.892 | $1,418.38 | 5.7% |
| ASTS | 235.571 | $23.02 | 5.6% |
| ON | 79.224 | $64.65 | 5.3% |
| PANW | 10.997 | $455.27 | 5.2% |
| NKE | 146.475 | $33.59 | 5.1% |
| INTU | 17.792 | $269.89 | 5.0% |
| ZS | 18.184 | $262.15 | 4.9% |
| VRTX | 9.181 | $516.94 | 4.9% |
| BKNG | 32.127 | $146.09 | 4.8% |
| LULU | 51.857 | $90.50 | 4.8% |
| LMT | 8.003 | $578.30 | 4.8% |
| QBTS | 528.498 | $8.69 | 4.7% |
| CAT | 7.967 | $544.63 | 4.5% |
| GD | 11.285 | $358.98 | 4.2% |
| CURE | 28.458 | $141.04 | 4.1% |

## Orders queued for next open

none
