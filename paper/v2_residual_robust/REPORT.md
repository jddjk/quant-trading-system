# Paper account: `v2_residual_robust`

v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-06 |
**Trading days:** 1 | **Fingerprint:** `35542ce1a76eaca3`

**NAV: $100,000.00 (+0.00%)** | Cash $100,000.00

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: VIX > 25; VIX term inversion; BOCPD changepoint + falling market
* VIX 25.6, VIX/VIX3M 1.04, SPY vs 200d +1.1%,
  BOCPD short-run prob 0.98, shift (Mahalanobis^2) 10.1
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| (cash only) | | | |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, COP 5.5%, DUK 5.0%, KO 5.0%, PANW 3.8%, UNP 3.7%, HON 3.5%, LQD 3.5%, CL 3.1%, GD 3.1%, CVX 2.8%, ABBV 2.5%, META 2.5%, COST 1.8%, LMT 1.7%, SNOW 1.4%, PEP 1.4%, RTX 1.1%, QBTS 0.9%, AAPL 0.9%, VZ 0.1%, XOM 0.1%
