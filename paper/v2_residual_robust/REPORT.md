# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $100,524.91 (+0.52%)** | Cash $15,220.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.9, VIX/VIX3M 0.96, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.97, shift (Mahalanobis^2) 11.5
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| IEF | 152.157 | $91.80 | 13.9% |
| TLT | 127.644 | $81.96 | 10.4% |
| SHY | 85.753 | $81.59 | 7.0% |
| COP | 40.757 | $134.47 | 5.5% |
| KO | 52.143 | $96.03 | 5.0% |
| DUK | 38.805 | $128.10 | 4.9% |
| PANW | 11.785 | $330.89 | 3.9% |
| UNP | 12.797 | $297.01 | 3.8% |
| HON | 15.863 | $229.00 | 3.6% |
| LQD | 33.394 | $104.67 | 3.5% |
| CL | 32.089 | $97.94 | 3.1% |
| GD | 8.634 | $362.07 | 3.1% |
| CVX | 13.259 | $210.78 | 2.8% |
| META | 3.901 | $641.37 | 2.5% |
| ABBV | 8.509 | $293.30 | 2.5% |
| COST | 1.740 | $1,066.18 | 1.8% |
| LMT | 3.035 | $588.19 | 1.8% |
| SNOW | 5.108 | $291.14 | 1.5% |
| PEP | 9.819 | $141.88 | 1.4% |
| RTX | 5.883 | $196.31 | 1.1% |
| QBTS | 83.934 | $11.47 | 1.0% |
| AAPL | 2.540 | $350.69 | 0.9% |

## Orders queued for next open

none
