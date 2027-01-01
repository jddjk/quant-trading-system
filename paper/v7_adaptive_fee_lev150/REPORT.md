# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 36 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $91,954.08 (-8.05%)** | Cash $404.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -8.0% | -45.3% | 25.4% | -2.25 | -2.43 | -12.1% | -3.74 |
| SPY | -2.8% | -18.2% | 24.6% | -0.70 | -1.08 | -9.4% | -1.94 |
| QQQ | -1.3% | -8.7% | 35.9% | -0.10 | -0.16 | -11.9% | -0.73 |
| 60/40 | -1.9% | -13.0% | 13.4% | -0.98 | -1.58 | -5.3% | -2.48 |
| EW universe | -0.7% | -4.9% | 26.9% | -0.08 | -0.13 | -10.8% | -0.45 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 88.3%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 119.534 | $81.15 | 10.5% |
| LULU | 57.536 | $97.86 | 6.1% |
| ASTS | 187.556 | $25.19 | 5.1% |
| ZS | 15.394 | $304.39 | 5.1% |
| TMO | 6.057 | $724.79 | 4.8% |
| JPM | 14.135 | $308.22 | 4.7% |
| BLK | 3.883 | $1,121.94 | 4.7% |
| SBUX | 40.362 | $107.37 | 4.7% |
| NKE | 133.398 | $32.47 | 4.7% |
| ON | 64.864 | $66.52 | 4.7% |
| ADBE | 21.239 | $201.79 | 4.7% |
| BAC | 90.939 | $46.70 | 4.6% |
| DE | 6.752 | $627.68 | 4.6% |
| SO | 44.954 | $93.27 | 4.6% |
| TJX | 29.709 | $139.91 | 4.5% |
| DUK | 32.319 | $127.99 | 4.5% |
| QBTS | 467.395 | $8.81 | 4.5% |
| ISRG | 9.489 | $429.76 | 4.4% |
| CL | 42.769 | $94.20 | 4.4% |
| REGN | 2.078 | $1,038.25 | 2.3% |
| MELI | 0.741 | $1,465.02 | 1.2% |

## Orders queued for next open

SHY 10.0%, ISRG 5.6%, NKE 5.4%, ON 5.4%, ASTS 5.4%, MELI 5.1%, CRM 5.0%, TJX 4.6%, LULU 4.5%, ZS 4.5%, QBTS 4.5%, JPM 4.5%, ADBE 4.5%, BAC 4.5%, SBUX 4.5%, DE 4.5%, QCOM 4.5%, RGTI 4.5%, BA 3.3%, DUK 2.8%, DDOG 2.5%
