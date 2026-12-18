# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-17 |
**Trading days:** 29 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $100,160.47 (+0.16%)** | Cash $4,362.55

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.2% | 1.5% | 13.6% | 0.18 | 0.27 | -5.5% | 0.26 |
| SPY | -2.2% | -18.1% | 27.8% | -0.56 | -0.91 | -9.4% | -1.93 |
| QQQ | 1.7% | 16.6% | 40.9% | 0.56 | 0.99 | -11.9% | 1.40 |
| 60/40 | -1.5% | -12.6% | 15.2% | -0.76 | -1.30 | -5.3% | -2.37 |
| EW universe | 1.0% | 9.7% | 30.9% | 0.44 | 0.84 | -10.8% | 0.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 20.4, VIX/VIX3M 0.93, SPY vs 200d -2.0%,
  BOCPD short-run prob 0.02, shift (Mahalanobis^2) 11.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 894.053 | $81.36 | 72.6% |
| CURE | 9.529 | $144.58 | 1.4% |
| HON | 6.102 | $221.11 | 1.3% |
| PFE | 51.388 | $26.01 | 1.3% |
| MSFT | 3.042 | $439.20 | 1.3% |
| MDLZ | 21.263 | $62.62 | 1.3% |
| CRM | 8.348 | $159.24 | 1.3% |
| COP | 10.444 | $127.07 | 1.3% |
| COST | 1.301 | $1,019.70 | 1.3% |
| CVX | 6.714 | $196.74 | 1.3% |
| GILD | 8.481 | $154.56 | 1.3% |
| MS | 4.743 | $167.80 | 0.8% |
| LABU | 3.050 | $249.86 | 0.8% |
| INTC | 11.934 | $58.59 | 0.7% |
| TMO | 0.928 | $712.05 | 0.7% |
| TJX | 4.717 | $138.80 | 0.7% |
| ASTS | 17.982 | $25.96 | 0.5% |
| MELI | 0.297 | $1,445.32 | 0.4% |
| ON | 5.777 | $70.80 | 0.4% |
| CAT | 0.675 | $569.64 | 0.4% |
| NEE | 4.696 | $81.33 | 0.4% |
| UBER | 6.456 | $58.93 | 0.4% |
| VRTX | 0.719 | $528.35 | 0.4% |
| LULU | 4.108 | $92.37 | 0.4% |
| ISRG | 0.921 | $410.22 | 0.4% |
| BKNG | 2.539 | $148.21 | 0.4% |
| ZS | 1.399 | $268.91 | 0.4% |
| QBTS | 40.373 | $9.32 | 0.4% |
| NKE | 11.054 | $34.01 | 0.4% |
| INTU | 1.371 | $274.02 | 0.4% |
| DE | 0.599 | $613.52 | 0.4% |
| RGTI | 26.856 | $11.25 | 0.3% |

## Orders queued for next open

SHY 66.5%, HON 3.3%, DRN 2.3%, COST 2.2%, PFE 2.2%, CURE 1.9%, QBTS 1.2%, LULU 1.2%, ASTS 1.2%, VRTX 1.1%, NKE 1.1%, MELI 1.1%, DE 1.1%, BKNG 1.1%, ON 1.1%, ZS 1.1%, CAT 1.1%, MS 1.1%, NEE 1.1%, TMO 1.1%, UBER 1.1%, TJX 1.1%, LABU 1.0%, BA 0.8%, INTU 0.7%, RGTI 0.5%, ISRG 0.4%, REGN 0.3%, ADBE 0.2%
