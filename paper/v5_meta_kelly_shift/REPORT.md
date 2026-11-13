# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-11 |
**Trading days:** 4 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $101,743.85 (+1.74%)** | Cash $-375.69

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.7% | 327.3% | 15.0% | 13.82 | nan | -0.3% | 1019.00 |
| SPY | 3.3% | 1472.9% | 21.9% | 15.97 | nan | -0.4% | 4002.20 |
| QQQ | 5.2% | 7109.9% | 34.4% | 14.68 | nan | -0.7% | 10523.15 |
| 60/40 | 1.6% | 279.5% | 15.9% | 12.51 | nan | -0.6% | 497.07 |
| EW universe | 4.6% | 4223.1% | 28.2% | 15.99 | nan | -0.3% | 15497.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.5, VIX/VIX3M 0.91, SPY vs 200d +4.3%,
  BOCPD short-run prob 0.90, shift (Mahalanobis^2) 11.3
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 395.009 | $81.31 | 31.6% |
| UNP | 16.164 | $302.11 | 4.8% |
| V | 10.466 | $425.55 | 4.4% |
| SSO | 49.497 | $68.08 | 3.3% |
| SNOW | 8.980 | $301.22 | 2.7% |
| PANW | 7.782 | $334.47 | 2.6% |
| ZS | 12.909 | $193.79 | 2.5% |
| ON | 33.951 | $73.62 | 2.5% |
| QBTS | 227.735 | $10.65 | 2.4% |
| ADBE | 9.990 | $237.60 | 2.3% |
| LULU | 22.031 | $107.45 | 2.3% |
| REGN | 2.357 | $959.41 | 2.2% |
| LMT | 3.704 | $610.05 | 2.2% |
| DDOG | 12.179 | $184.38 | 2.2% |
| TMO | 3.109 | $717.71 | 2.2% |
| NVDA | 12.811 | $173.73 | 2.2% |
| MCHP | 35.689 | $62.13 | 2.2% |
| UNH | 5.497 | $402.94 | 2.2% |
| DRN | 210.224 | $10.47 | 2.2% |
| ETN | 6.085 | $360.62 | 2.2% |
| MELI | 1.450 | $1,512.02 | 2.2% |
| CL | 22.354 | $98.00 | 2.2% |
| JPM | 6.373 | $343.39 | 2.2% |
| FAS | 12.010 | $181.49 | 2.1% |
| META | 3.445 | $628.77 | 2.1% |
| MRK | 14.652 | $147.18 | 2.1% |
| NEE | 22.550 | $85.99 | 1.9% |
| RGTI | 174.247 | $11.11 | 1.9% |
| CURE | 10.177 | $177.61 | 1.8% |
| LABU | 4.185 | $241.75 | 1.0% |

## Orders queued for next open

SHY 29.4%, QBTS 4.3%, RGTI 4.3%, V 4.3%, NVDA 4.1%, SSO 3.2%, ZS 2.5%, LULU 2.5%, SNOW 2.4%, ADBE 2.3%, REGN 2.2%, CL 2.2%, DDOG 2.2%, UNP 2.2%, MRK 2.2%, PANW 2.2%, LMT 2.2%, NEE 2.2%, ETN 2.2%, TMO 2.2%, META 2.2%, MELI 2.2%, MCHP 2.2%, MSFT 2.2%, IONQ 2.2%, DRN 2.1%, FAS 2.0%, CURE 1.7%, FTNT 1.4%, LABU 0.9%
