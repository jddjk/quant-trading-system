# Paper account: `v4_risk2_220`

RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `aeab560fb4dd2950`

**NAV: $93,793.60 (-6.21%)** | Cash $346.34

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.2% | -35.4% | 24.5% | -1.56 | -2.21 | -11.3% | -3.13 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 90.5%
* Model trained through: 2026-10-30

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 423.212 | $80.92 | 36.5% |
| DRN | 1226.608 | $9.88 | 12.9% |
| CURE | 67.404 | $150.27 | 10.8% |
| ASTS | 208.055 | $24.83 | 5.5% |
| LULU | 48.683 | $98.66 | 5.1% |
| NKE | 145.771 | $32.44 | 5.0% |
| ON | 71.369 | $65.46 | 5.0% |
| ZS | 15.449 | $301.12 | 5.0% |
| MELI | 3.083 | $1,478.85 | 4.9% |
| QBTS | 500.539 | $8.45 | 4.5% |
| VRTX | 8.084 | $512.51 | 4.4% |

## Orders queued for next open

SHY 48.0%, CURE 12.0%, NKE 5.0%, LULU 5.0%, ZS 5.0%, ASTS 5.0%, MELI 5.0%, QBTS 5.0%, ON 5.0%, GILD 4.4%, REGN 0.6%
