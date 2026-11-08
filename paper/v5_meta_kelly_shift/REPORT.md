# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-06 |
**Trading days:** 1 | **Fingerprint:** `e6d8c3dcbb437fed`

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
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| (cash only) | | | |

## Orders queued for next open

SHY 36.5%, LMT 4.3%, ZS 2.6%, UNP 2.5%, SNOW 2.5%, PANW 2.5%, COP 2.5%, LULU 2.5%, QBTS 2.4%, ADBE 2.4%, DRN 2.2%, DDOG 2.2%, REGN 2.2%, ON 2.2%, CL 2.2%, MRK 2.2%, META 2.2%, TMO 2.2%, MCHP 2.2%, RTX 2.2%, ADI 2.2%, TXN 2.2%, GD 2.2%, JNJ 2.2%, FAS 2.1%, NEE 2.0%, MU 1.9%, CURE 1.7%, LABU 1.0%, ETN 0.2%
