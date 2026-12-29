# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-28 |
**Trading days:** 35 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $101,241.10 (+1.24%)** | Cash $7,502.94

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.2% | 9.6% | 12.5% | 0.75 | 1.07 | -5.5% | 1.74 |
| SPY | 0.8% | 5.9% | 25.7% | 0.33 | 0.51 | -9.4% | 0.63 |
| QQQ | 3.6% | 30.2% | 37.6% | 0.86 | 1.44 | -11.9% | 2.54 |
| 60/40 | 0.2% | 1.8% | 14.2% | 0.18 | 0.29 | -5.3% | 0.35 |
| EW universe | 3.5% | 28.7% | 28.8% | 0.98 | 1.72 | -10.9% | 2.64 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.4, VIX/VIX3M 0.85, SPY vs 200d +0.7%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 10.6
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 536.734 | $81.12 | 43.0% |
| QBTS | 529.141 | $8.72 | 4.6% |
| REGN | 2.557 | $1,040.00 | 2.6% |
| NKE | 65.735 | $33.69 | 2.2% |
| PANW | 4.399 | $500.11 | 2.2% |
| IONQ | 73.317 | $29.57 | 2.1% |
| ASTS | 81.313 | $26.50 | 2.1% |
| LULU | 20.996 | $99.08 | 2.1% |
| FAS | 12.716 | $155.94 | 2.0% |
| DRN | 175.074 | $11.01 | 1.9% |
| CVX | 8.388 | $213.21 | 1.8% |
| SBUX | 16.535 | $107.89 | 1.8% |
| COP | 12.924 | $137.63 | 1.8% |
| TMO | 2.425 | $727.25 | 1.7% |
| AXP | 5.745 | $306.86 | 1.7% |
| HON | 7.503 | $234.90 | 1.7% |
| NEE | 20.873 | $84.14 | 1.7% |
| ZS | 6.054 | $289.85 | 1.7% |
| DE | 2.738 | $639.28 | 1.7% |
| MELI | 1.152 | $1,515.59 | 1.7% |
| MS | 10.382 | $167.95 | 1.7% |
| ON | 25.197 | $69.19 | 1.7% |
| VRTX | 3.336 | $522.51 | 1.7% |
| AMGN | 3.664 | $474.83 | 1.7% |
| CURE | 9.529 | $154.61 | 1.5% |
| AMAT | 4.299 | $303.99 | 1.3% |
| LABU | 3.546 | $225.09 | 0.8% |

## Orders queued for next open

SHY 44.8%, QBTS 4.3%, REGN 2.6%, MELI 2.4%, NKE 2.2%, LULU 2.2%, CVX 2.2%, COP 2.2%, ZS 2.2%, VRTX 2.2%, NEE 2.2%, AXP 2.2%, PANW 2.2%, ON 2.2%, ASTS 2.2%, IONQ 2.2%, TMO 2.2%, SBUX 2.2%, HON 2.2%, AMGN 2.2%, GILD 2.0%, DRN 1.9%, DE 1.8%, FAS 1.7%, CURE 1.6%, AMAT 1.3%, MU 0.7%
