# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $102,793.49 (+2.79%)** | Cash $514.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 2.8% | 26.0% | 22.9% | 1.11 | 1.68 | -8.5% | 3.07 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 308.731 | $81.05 | 24.3% |
| ASTS | 235.571 | $32.83 | 7.5% |
| MELI | 3.892 | $1,488.75 | 5.6% |
| ON | 79.224 | $71.07 | 5.5% |
| QBTS | 528.498 | $10.49 | 5.4% |
| PANW | 10.997 | $493.26 | 5.3% |
| ZS | 18.184 | $286.19 | 5.1% |
| INTU | 17.792 | $276.47 | 4.8% |
| LMT | 8.003 | $609.81 | 4.7% |
| BKNG | 32.127 | $151.25 | 4.7% |
| VRTX | 9.181 | $524.14 | 4.7% |
| NKE | 146.475 | $32.39 | 4.6% |
| LULU | 51.857 | $89.94 | 4.5% |
| CAT | 7.967 | $581.44 | 4.5% |
| GD | 11.285 | $374.88 | 4.1% |
| CURE | 28.458 | $147.00 | 4.1% |

## Orders queued for next open

none
