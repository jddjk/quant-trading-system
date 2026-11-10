# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-09 |
**Trading days:** 2 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $101,560.51 (+1.56%)** | Cash $210.74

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
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 447.406 | $81.59 | 35.9% |
| LMT | 7.594 | $588.19 | 4.4% |
| SNOW | 8.980 | $291.14 | 2.6% |
| QBTS | 227.735 | $11.47 | 2.6% |
| PANW | 7.782 | $330.89 | 2.5% |
| ZS | 12.909 | $199.04 | 2.5% |
| UNP | 8.607 | $297.01 | 2.5% |
| COP | 18.494 | $134.47 | 2.4% |
| LULU | 22.031 | $112.53 | 2.4% |
| ADBE | 9.990 | $237.32 | 2.3% |
| ON | 33.951 | $69.11 | 2.3% |
| ADI | 5.891 | $394.66 | 2.3% |
| TXN | 7.741 | $295.73 | 2.3% |
| MCHP | 37.091 | $61.50 | 2.2% |
| TMO | 3.109 | $721.63 | 2.2% |
| RTX | 11.301 | $196.31 | 2.2% |
| DRN | 210.224 | $10.53 | 2.2% |
| META | 3.445 | $641.37 | 2.2% |
| JNJ | 7.820 | $282.11 | 2.2% |
| GD | 6.059 | $362.07 | 2.2% |
| CL | 22.354 | $97.94 | 2.2% |
| DDOG | 12.179 | $179.62 | 2.2% |
| MRK | 14.652 | $148.76 | 2.1% |
| REGN | 2.357 | $919.96 | 2.1% |
| FAS | 12.010 | $175.62 | 2.1% |
| MU | 2.698 | $733.15 | 1.9% |
| NEE | 22.550 | $86.86 | 1.9% |
| CURE | 10.177 | $176.05 | 1.8% |
| LABU | 4.185 | $245.11 | 1.0% |

## Orders queued for next open

SHY 27.2%, UNP 4.8%, LMT 4.3%, SSO 3.2%, LULU 2.6%, ZS 2.6%, SNOW 2.5%, PANW 2.5%, QBTS 2.4%, ADBE 2.4%, REGN 2.2%, CL 2.2%, DDOG 2.2%, MRK 2.2%, META 2.2%, TMO 2.2%, RGTI 2.2%, NEE 2.2%, RTX 2.2%, TXN 2.2%, GD 2.2%, MELI 2.2%, JPM 2.2%, UNH 2.2%, V 2.2%, ON 2.2%, COP 2.1%, ETN 2.1%, DRN 2.0%, FAS 2.0%, CURE 1.6%, LABU 0.9%
