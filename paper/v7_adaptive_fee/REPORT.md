# Paper account: `v7_adaptive_fee`

Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 32 | **Fingerprint:** `91d80b3ae562faae`

**NAV: $100,469.25 (+0.47%)** | Cash $420.71

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.5% | 3.9% | 20.6% | 0.28 | 0.30 | -6.4% | 0.61 |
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
| SHY | 123.696 | $81.08 | 10.0% |
| LULU | 59.539 | $95.47 | 5.7% |
| ASTS | 194.085 | $28.56 | 5.5% |
| ON | 67.122 | $69.32 | 4.6% |
| ZS | 15.930 | $287.24 | 4.6% |
| NKE | 138.043 | $33.01 | 4.5% |
| BLK | 4.018 | $1,129.72 | 4.5% |
| JPM | 14.628 | $308.99 | 4.5% |
| TMO | 6.268 | $719.78 | 4.5% |
| ADBE | 21.978 | $205.06 | 4.5% |
| HON | 19.441 | $231.82 | 4.5% |
| DE | 6.988 | $638.08 | 4.4% |
| BAC | 94.193 | $46.89 | 4.4% |
| SBUX | 41.772 | $105.40 | 4.4% |
| SO | 46.531 | $93.43 | 4.3% |
| QBTS | 483.667 | $8.97 | 4.3% |
| TJX | 30.751 | $138.94 | 4.3% |
| ISRG | 9.795 | $436.00 | 4.3% |
| DUK | 33.452 | $127.59 | 4.2% |
| CL | 44.268 | $95.81 | 4.2% |
| REGN | 2.150 | $1,043.34 | 2.2% |
| MELI | 0.768 | $1,517.36 | 1.2% |

## Orders queued for next open

none
