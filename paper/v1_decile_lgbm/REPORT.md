# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `584ceae036a97307`

**NAV: $97,441.31 (-2.56%)** | Cash $14,089.99

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -2.6% | -18.5% | 7.8% | -2.41 | -2.97 | -4.8% | -3.82 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Calibration (ACICalibrator): risk multiplier 1.00, realised coverage 91.1%
* Model trained through: 2026-11-05

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 150.321 | $90.75 | 14.0% |
| TLT | 127.418 | $79.89 | 10.4% |
| SHY | 84.182 | $81.08 | 7.0% |
| SO | 56.746 | $93.43 | 5.4% |
| LULU | 55.057 | $95.47 | 5.4% |
| HON | 22.449 | $231.82 | 5.3% |
| GD | 13.184 | $379.17 | 5.1% |
| PFE | 186.910 | $26.45 | 5.1% |
| VRTX | 9.188 | $522.31 | 4.9% |
| BLK | 4.173 | $1,129.72 | 4.8% |
| MS | 27.951 | $167.72 | 4.8% |
| DE | 7.172 | $638.08 | 4.7% |
| LQD | 33.121 | $103.03 | 3.5% |
| LMT | 4.522 | $620.56 | 2.9% |
| GS | 2.457 | $815.61 | 2.1% |

## Orders queued for next open

none
