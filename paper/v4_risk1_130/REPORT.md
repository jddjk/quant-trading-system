# Paper account: `v4_risk1_130`

RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `78dfbffa67412fba`

**NAV: $101,540.15 (+1.54%)** | Cash $514.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.5% | 13.2% | 22.9% | 0.65 | 1.02 | -8.5% | 1.56 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.2%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 308.731 | $81.07 | 24.6% |
| ASTS | 235.571 | $30.12 | 7.0% |
| MELI | 3.892 | $1,508.90 | 5.8% |
| PANW | 10.997 | $492.88 | 5.3% |
| ON | 79.224 | $68.06 | 5.3% |
| ZS | 18.184 | $282.74 | 5.1% |
| QBTS | 528.498 | $9.38 | 4.9% |
| INTU | 17.792 | $278.02 | 4.9% |
| LMT | 8.003 | $614.74 | 4.8% |
| BKNG | 32.127 | $152.83 | 4.8% |
| NKE | 146.475 | $32.62 | 4.7% |
| LULU | 51.857 | $91.71 | 4.7% |
| VRTX | 9.181 | $517.44 | 4.7% |
| CAT | 7.967 | $574.32 | 4.5% |
| GD | 11.285 | $378.31 | 4.2% |
| CURE | 28.458 | $148.01 | 4.1% |

## Orders queued for next open

SHY 22.0%, LULU 5.6%, MELI 5.5%, ASTS 5.0%, QBTS 5.0%, ON 5.0%, ZS 5.0%, NKE 5.0%, VRTX 5.0%, PANW 5.0%, CAT 5.0%, BKNG 5.0%, DRN 4.5%, DE 4.4%, LMT 4.2%, INTU 3.9%, CURE 3.5%, ISRG 1.4%
