# Paper account: `v7_adaptive_fee_lev150`

v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 32 | **Fingerprint:** `f36217bcb92562a1`

**NAV: $97,088.12 (-2.91%)** | Cash $404.90

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.9% | -21.4% | 22.0% | -0.97 | -1.29 | -10.5% | -2.04 |
| SPY | -2.1% | -15.9% | 26.0% | -0.53 | -0.81 | -9.4% | -1.69 |
| QQQ | -0.1% | -1.1% | 38.1% | 0.15 | 0.25 | -11.9% | -0.09 |
| 60/40 | -1.4% | -11.1% | 14.1% | -0.73 | -1.19 | -5.3% | -2.11 |
| EW universe | -0.2% | -1.9% | 28.4% | 0.06 | 0.12 | -10.8% | -0.18 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 119.534 | $81.08 | 10.0% |
| LULU | 57.536 | $95.47 | 5.7% |
| ASTS | 187.556 | $28.56 | 5.5% |
| ON | 64.864 | $69.32 | 4.6% |
| ZS | 15.394 | $287.24 | 4.6% |
| NKE | 133.398 | $33.01 | 4.5% |
| BLK | 3.883 | $1,129.72 | 4.5% |
| JPM | 14.135 | $308.99 | 4.5% |
| TMO | 6.057 | $719.78 | 4.5% |
| ADBE | 21.239 | $205.06 | 4.5% |
| HON | 18.785 | $231.82 | 4.5% |
| DE | 6.752 | $638.08 | 4.4% |
| BAC | 90.939 | $46.89 | 4.4% |
| SBUX | 40.362 | $105.40 | 4.4% |
| SO | 44.954 | $93.43 | 4.3% |
| QBTS | 467.395 | $8.97 | 4.3% |
| ISRG | 9.489 | $436.00 | 4.3% |
| TJX | 29.709 | $138.94 | 4.3% |
| DUK | 32.319 | $127.59 | 4.2% |
| CL | 42.769 | $95.81 | 4.2% |
| REGN | 2.078 | $1,043.34 | 2.2% |
| MELI | 0.741 | $1,517.36 | 1.2% |

## Orders queued for next open

none
