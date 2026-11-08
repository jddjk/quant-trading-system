# Paper account: `v1_decile_lgbm`

Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-06 |
**Trading days:** 1 | **Fingerprint:** `584ceae036a97307`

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

IEF 14.0%, TLT 10.5%, SHY 7.0%, UNP 5.4%, CL 5.0%, REGN 5.0%, NEE 5.0%, PFE 5.0%, LMT 5.0%, TMO 5.0%, HON 5.0%, BLK 5.0%, GOOGL 3.9%, LQD 3.5%, JNJ 0.5%, COP 0.1%
