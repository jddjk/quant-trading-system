# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 3 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $101,234.35 (+1.23%)** | Cash $-729.79

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.2% | 369.2% | 21.1% | 11.36 | nan | -0.3% | 1149.45 |
| SPY | 2.0% | 1097.0% | 30.7% | 10.89 | nan | -0.4% | 2980.83 |
| QQQ | 2.8% | 3324.5% | 47.4% | 9.26 | nan | -0.7% | 4920.47 |
| 60/40 | 0.8% | 181.1% | 22.0% | 8.12 | nan | -0.6% | 322.15 |
| EW universe | 3.0% | 4253.3% | 39.6% | 11.86 | nan | -0.2% | 17792.26 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 336.824 | $81.32 | 27.1% |
| UNP | 16.164 | $300.62 | 4.8% |
| LMT | 7.594 | $603.12 | 4.5% |
| SSO | 49.497 | $66.37 | 3.2% |
| SNOW | 8.980 | $295.76 | 2.6% |
| PANW | 7.782 | $326.36 | 2.5% |
| ZS | 12.909 | $194.92 | 2.5% |
| COP | 18.494 | $135.59 | 2.5% |
| LULU | 22.031 | $110.37 | 2.4% |
| QBTS | 227.735 | $10.48 | 2.4% |
| ADBE | 9.990 | $236.70 | 2.3% |
| ON | 33.951 | $69.61 | 2.3% |
| TXN | 7.741 | $300.52 | 2.3% |
| RTX | 11.301 | $200.27 | 2.2% |
| TMO | 3.109 | $718.20 | 2.2% |
| UNH | 5.497 | $405.12 | 2.2% |
| GD | 6.059 | $367.44 | 2.2% |
| META | 3.445 | $641.39 | 2.2% |
| DRN | 210.224 | $10.49 | 2.2% |
| V | 5.202 | $423.00 | 2.2% |
| CL | 22.354 | $98.09 | 2.2% |
| JPM | 6.373 | $342.07 | 2.2% |
| DDOG | 12.179 | $178.40 | 2.1% |
| MRK | 14.652 | $148.05 | 2.1% |
| MELI | 1.450 | $1,490.24 | 2.1% |
| REGN | 2.357 | $916.06 | 2.1% |
| ETN | 6.085 | $354.22 | 2.1% |
| FAS | 12.010 | $178.50 | 2.1% |
| RGTI | 174.247 | $12.15 | 2.1% |
| NEE | 22.550 | $86.27 | 1.9% |
| CURE | 10.177 | $177.61 | 1.8% |
| LABU | 4.185 | $236.32 | 1.0% |

## Orders queued for next open

SHY 31.5%, UNP 4.3%, V 4.3%, SSO 3.2%, LULU 2.6%, ZS 2.6%, PANW 2.5%, RGTI 2.5%, SNOW 2.5%, QBTS 2.5%, ADBE 2.4%, REGN 2.2%, DDOG 2.2%, CL 2.2%, MRK 2.2%, LMT 2.2%, NEE 2.2%, META 2.2%, TMO 2.2%, MELI 2.2%, JPM 2.2%, UNH 2.2%, MCHP 2.2%, NVDA 2.2%, ETN 2.2%, ON 2.2%, DRN 2.0%, FAS 2.0%, CURE 1.6%, LABU 0.9%, FTNT 0.0%
