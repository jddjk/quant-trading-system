# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-16 |
**Trading days:** 28 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $99,776.95 (-0.22%)** | Cash $329.40

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | -0.2% | -2.1% | 13.8% | -0.18 | -0.28 | -5.5% | -0.37 |
| SPY | -5.3% | -40.0% | 26.2% | -1.81 | -2.77 | -9.4% | -4.26 |
| QQQ | -2.6% | -21.9% | 39.4% | -0.47 | -0.79 | -11.9% | -1.85 |
| 60/40 | -3.1% | -25.4% | 14.5% | -1.95 | -3.16 | -5.3% | -4.78 |
| EW universe | -2.2% | -18.5% | 29.8% | -0.57 | -1.05 | -10.8% | -1.72 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA; distribution shift (Mahalanobis 99%)
* VIX 23.8, VIX/VIX3M 0.97, SPY vs 200d -5.1%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 21.5
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 1034.397 | $81.50 | 84.5% |
| TMO | 1.671 | $698.45 | 1.2% |
| MS | 4.743 | $161.36 | 0.8% |
| GILD | 4.833 | $155.24 | 0.8% |
| VZ | 15.636 | $47.83 | 0.7% |
| COST | 0.737 | $1,013.51 | 0.7% |
| KO | 8.005 | $93.14 | 0.7% |
| CVX | 3.862 | $192.81 | 0.7% |
| COP | 5.995 | $123.54 | 0.7% |
| MDLZ | 11.783 | $62.59 | 0.7% |
| MSFT | 1.745 | $422.29 | 0.7% |
| CRM | 4.651 | $156.77 | 0.7% |
| CURE | 4.345 | $141.04 | 0.6% |
| MELI | 0.297 | $1,418.38 | 0.4% |
| ASTS | 17.982 | $23.02 | 0.4% |
| UBER | 6.456 | $58.30 | 0.4% |
| NEE | 4.696 | $80.09 | 0.4% |
| ISRG | 0.921 | $407.17 | 0.4% |
| ON | 5.777 | $64.65 | 0.4% |
| LULU | 4.108 | $90.50 | 0.4% |
| VRTX | 0.719 | $516.94 | 0.4% |
| NKE | 11.054 | $33.59 | 0.4% |
| BKNG | 2.539 | $146.09 | 0.4% |
| INTU | 1.371 | $269.89 | 0.4% |
| CAT | 0.675 | $544.63 | 0.4% |
| ZS | 1.399 | $262.15 | 0.4% |
| DE | 0.599 | $604.01 | 0.4% |
| QBTS | 40.373 | $8.69 | 0.4% |
| RGTI | 26.856 | $10.42 | 0.3% |

## Orders queued for next open

SHY 72.9%, CURE 1.4%, CRM 1.3%, MSFT 1.3%, MDLZ 1.3%, GILD 1.3%, COP 1.3%, CVX 1.3%, COST 1.3%, HON 1.3%, PFE 1.3%, LABU 0.7%, ASTS 0.7%, QBTS 0.7%, MELI 0.7%, VRTX 0.7%, NKE 0.7%, LULU 0.7%, BKNG 0.7%, ON 0.7%, DE 0.7%, INTC 0.7%, CAT 0.7%, TMO 0.7%, TJX 0.7%, ISRG 0.7%, UBER 0.7%, NEE 0.7%, ZS 0.6%, MS 0.6%, RGTI 0.5%, INTU 0.4%, ADBE 0.2%, BA 0.1%
