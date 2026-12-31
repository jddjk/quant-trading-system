# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 36 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $101,474.86 (+1.47%)** | Cash $4,667.85

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.5% | 11.1% | 12.3% | 0.88 | 1.23 | -5.5% | 2.02 |
| SPY | 0.5% | 3.4% | 25.4% | 0.24 | 0.38 | -9.4% | 0.36 |
| QQQ | 3.0% | 23.9% | 37.1% | 0.74 | 1.23 | -11.9% | 2.01 |
| 60/40 | -0.0% | -0.2% | 14.0% | 0.05 | 0.08 | -5.3% | -0.05 |
| EW universe | 3.2% | 25.5% | 27.7% | 0.93 | 1.56 | -10.7% | 2.39 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 560.106 | $81.11 | 44.8% |
| QBTS | 529.141 | $8.99 | 4.7% |
| REGN | 2.557 | $1,048.05 | 2.6% |
| MELI | 1.610 | $1,493.68 | 2.4% |
| IONQ | 73.317 | $32.05 | 2.3% |
| PANW | 4.399 | $507.71 | 2.2% |
| NKE | 65.735 | $33.42 | 2.2% |
| ASTS | 81.313 | $26.47 | 2.1% |
| GILD | 12.431 | $165.89 | 2.0% |
| LULU | 20.996 | $97.78 | 2.0% |
| FAS | 12.716 | $155.19 | 1.9% |
| DRN | 175.074 | $10.73 | 1.9% |
| CVX | 8.388 | $215.13 | 1.8% |
| COP | 12.924 | $139.56 | 1.8% |
| SBUX | 16.535 | $107.82 | 1.8% |
| ZS | 6.054 | $293.71 | 1.8% |
| HON | 7.503 | $236.18 | 1.7% |
| TMO | 2.425 | $729.65 | 1.7% |
| AXP | 5.745 | $305.86 | 1.7% |
| NEE | 20.873 | $84.15 | 1.7% |
| AMGN | 3.664 | $476.59 | 1.7% |
| VRTX | 3.336 | $522.24 | 1.7% |
| DE | 2.738 | $636.11 | 1.7% |
| ON | 25.197 | $67.55 | 1.7% |
| CURE | 9.529 | $155.45 | 1.5% |
| AMAT | 4.299 | $298.04 | 1.3% |
| MU | 1.005 | $712.35 | 0.7% |

## Orders queued for next open

SHY 44.8%, QBTS 4.3%, REGN 2.6%, MELI 2.4%, LULU 2.2%, ZS 2.2%, NKE 2.2%, COP 2.2%, ASTS 2.2%, UBER 2.2%, CVX 2.2%, PANW 2.2%, NEE 2.2%, ON 2.2%, VRTX 2.2%, TMO 2.2%, HON 2.2%, AMGN 2.2%, GD 2.2%, AXP 2.2%, SBUX 2.2%, GILD 2.0%, DRN 1.9%, FAS 1.7%, MU 1.6%, CURE 1.6%
