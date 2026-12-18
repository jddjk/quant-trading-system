# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $99,552.35 (-0.45%)** | Cash $514.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.4% | -4.0% | 22.8% | -0.06 | -0.09 | -8.5% | -0.47 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 308.731 | $81.36 | 25.2% |
| ASTS | 235.571 | $25.96 | 6.1% |
| MELI | 3.892 | $1,445.32 | 5.6% |
| ON | 79.224 | $70.80 | 5.6% |
| PANW | 10.997 | $465.99 | 5.1% |
| NKE | 146.475 | $34.01 | 5.0% |
| QBTS | 528.498 | $9.32 | 4.9% |
| ZS | 18.184 | $268.91 | 4.9% |
| INTU | 17.792 | $274.02 | 4.9% |
| VRTX | 9.181 | $528.35 | 4.9% |
| LULU | 51.857 | $92.37 | 4.8% |
| BKNG | 32.127 | $148.21 | 4.8% |
| LMT | 8.003 | $582.65 | 4.7% |
| CAT | 7.967 | $569.64 | 4.6% |
| CURE | 28.458 | $144.58 | 4.1% |
| GD | 11.285 | $359.28 | 4.1% |

## Orders queued for next open

none
