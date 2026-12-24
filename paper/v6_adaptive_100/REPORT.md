# Paper account: `v6_adaptive_100`

Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 31 | **Fingerprint:** `de787c7b804d5afb`

**NAV: $93,891.21 (-6.11%)** | Cash $666.09

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -6.1% | -41.1% | 13.4% | -3.85 | -4.30 | -7.7% | -5.37 |
| SPY | -2.9% | -21.7% | 26.3% | -0.77 | -1.21 | -9.4% | -2.32 |
| QQQ | -1.3% | -10.6% | 38.6% | -0.10 | -0.17 | -11.9% | -0.89 |
| 60/40 | -1.9% | -14.9% | 14.3% | -1.00 | -1.65 | -5.3% | -2.83 |
| EW universe | -0.8% | -6.6% | 28.9% | -0.10 | -0.17 | -10.8% | -0.62 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.0%
* Model trained through: 2026-11-06

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 622.744 | $81.07 | 53.8% |
| FTNT | 11.743 | $196.73 | 2.5% |
| T | 93.686 | $23.95 | 2.4% |
| UBER | 36.290 | $60.92 | 2.4% |
| JPM | 7.160 | $307.50 | 2.3% |
| HON | 9.583 | $229.11 | 2.3% |
| IBM | 7.803 | $280.76 | 2.3% |
| BAC | 47.012 | $46.53 | 2.3% |
| ADBE | 10.584 | $205.89 | 2.3% |
| ZS | 7.664 | $282.74 | 2.3% |
| INTU | 7.706 | $278.02 | 2.3% |
| DDOG | 10.893 | $196.45 | 2.3% |
| SBUX | 20.352 | $104.72 | 2.3% |
| QBTS | 226.944 | $9.38 | 2.3% |
| DUK | 16.746 | $126.88 | 2.3% |
| PG | 12.196 | $173.94 | 2.3% |
| SO | 22.339 | $92.81 | 2.2% |
| NEE | 24.892 | $83.04 | 2.2% |
| AXP | 6.831 | $300.29 | 2.2% |
| NKE | 62.135 | $32.62 | 2.2% |
| MA | 2.756 | $669.88 | 2.0% |

## Orders queued for next open

SHY 10.0%, LULU 5.5%, CRM 5.4%, MELI 5.1%, NOW 4.9%, INTU 4.8%, ZS 4.5%, DDOG 4.5%, ON 4.5%, NKE 4.5%, IONQ 4.5%, RGTI 4.5%, UBER 4.5%, ADBE 4.5%, QBTS 4.5%, JPM 4.5%, FTNT 4.5%, HON 4.5%, BAC 4.5%, SBUX 4.5%, ISRG 0.9%, SHOP 0.4%
