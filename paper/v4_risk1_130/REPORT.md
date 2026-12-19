# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,253.24 (+1.25%)** | Cash $514.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.3% | 11.4% | 22.9% | 0.68 | 1.04 | -8.5% | 1.35 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 308.731 | $81.11 | 24.7% |
| ASTS | 235.571 | $28.12 | 6.5% |
| ON | 79.224 | $71.80 | 5.6% |
| MELI | 3.892 | $1,456.64 | 5.6% |
| QBTS | 528.498 | $10.42 | 5.4% |
| PANW | 10.997 | $487.45 | 5.3% |
| ZS | 18.184 | $284.45 | 5.1% |
| INTU | 17.792 | $277.76 | 4.9% |
| BKNG | 32.127 | $153.22 | 4.9% |
| VRTX | 9.181 | $524.96 | 4.8% |
| LMT | 8.003 | $601.16 | 4.8% |
| LULU | 51.857 | $90.66 | 4.6% |
| NKE | 146.475 | $31.75 | 4.6% |
| CAT | 7.967 | $571.11 | 4.5% |
| GD | 11.285 | $367.42 | 4.1% |
| CURE | 28.458 | $145.20 | 4.1% |

## Orders queued for next open

none
