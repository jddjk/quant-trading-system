# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $94,891.80 (-5.11%)** | Cash $-91.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -5.1% | -30.7% | 24.7% | -1.35 | -1.88 | -11.3% | -2.72 |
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
| SHY | 423.212 | $81.15 | 36.2% |
| DRN | 1226.608 | $10.30 | 13.3% |
| CURE | 67.404 | $152.83 | 10.9% |
| LULU | 57.971 | $97.86 | 6.0% |
| ZS | 17.619 | $304.39 | 5.7% |
| ON | 71.369 | $66.52 | 5.0% |
| NKE | 145.771 | $32.47 | 5.0% |
| MELI | 3.083 | $1,465.02 | 4.8% |
| QBTS | 500.539 | $8.81 | 4.6% |
| VRTX | 8.084 | $513.85 | 4.4% |
| ASTS | 159.480 | $25.19 | 4.2% |
| PANW | 0.173 | $522.92 | 0.1% |

## Orders queued for next open

SHY 36.0%, DRN 13.1%, CURE 10.9%, ASTS 5.5%, LULU 5.0%, NKE 5.0%, ZS 5.0%, ON 5.0%, QBTS 5.0%, MELI 5.0%, VRTX 4.5%
