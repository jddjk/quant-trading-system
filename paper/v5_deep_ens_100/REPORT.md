# Paper account: `v5_deep_ens_100`

Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `f842955f10cf6dbd`

**NAV: $100,323.41 (+0.32%)** | Cash $507.18

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.3% | 2.9% | 17.7% | 0.25 | 0.39 | -7.3% | 0.40 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 92.9%
* Model trained through: 2026-11-04

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 614.038 | $81.36 | 49.8% |
| SO | 30.828 | $91.70 | 2.8% |
| ON | 39.384 | $70.80 | 2.8% |
| DDOG | 13.848 | $201.23 | 2.8% |
| TMO | 3.630 | $712.05 | 2.6% |
| REGN | 2.501 | $1,023.72 | 2.6% |
| MS | 15.134 | $167.80 | 2.5% |
| VRTX | 4.728 | $528.35 | 2.5% |
| NKE | 73.159 | $34.01 | 2.5% |
| BKNG | 16.702 | $148.21 | 2.5% |
| LULU | 26.606 | $92.37 | 2.4% |
| AMGN | 5.137 | $471.95 | 2.4% |
| GD | 6.746 | $359.28 | 2.4% |
| HON | 10.956 | $221.11 | 2.4% |
| UNP | 8.260 | $278.78 | 2.3% |
| ZS | 8.543 | $268.91 | 2.3% |
| PFE | 88.109 | $26.01 | 2.3% |
| RGTI | 193.368 | $11.25 | 2.2% |
| ADBE | 10.164 | $202.45 | 2.1% |
| DE | 2.822 | $613.52 | 1.7% |
| COP | 11.410 | $127.07 | 1.4% |
| MDLZ | 16.076 | $62.62 | 1.0% |
| ISRG | 2.045 | $410.22 | 0.8% |
| BLK | 0.394 | $1,093.04 | 0.4% |

## Orders queued for next open

none
