# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-24 |
**Trading days:** 34 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $101,459.66 (+1.46%)** | Cash $300.46

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.5% | 11.7% | 12.7% | 0.88 | 1.26 | -5.5% | 2.13 |
| SPY | 1.0% | 7.9% | 26.1% | 0.40 | 0.62 | -9.4% | 0.84 |
| QQQ | 4.0% | 34.4% | 38.2% | 0.93 | 1.58 | -11.9% | 2.90 |
| 60/40 | 0.4% | 3.0% | 14.4% | 0.25 | 0.41 | -5.3% | 0.56 |
| EW universe | 3.6% | 31.3% | 29.0% | 1.04 | 1.90 | -10.8% | 2.90 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 14.8, VIX/VIX3M 0.79, SPY vs 200d +1.0%,
  BOCPD short-run prob 0.07, shift (Mahalanobis^2) 15.0
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 720.893 | $81.13 | 57.6% |
| QBTS | 418.215 | $9.18 | 3.8% |
| NKE | 65.735 | $33.29 | 2.2% |
| LULU | 20.996 | $96.18 | 2.0% |
| DRN | 175.074 | $11.01 | 1.9% |
| TMO | 2.425 | $728.27 | 1.7% |
| SBUX | 16.535 | $106.66 | 1.7% |
| MELI | 1.152 | $1,529.80 | 1.7% |
| AXP | 5.745 | $306.66 | 1.7% |
| COP | 12.924 | $136.24 | 1.7% |
| HON | 7.503 | $234.48 | 1.7% |
| CVX | 8.388 | $209.73 | 1.7% |
| DE | 2.738 | $641.24 | 1.7% |
| REGN | 1.672 | $1,049.51 | 1.7% |
| VRTX | 3.336 | $525.41 | 1.7% |
| NEE | 20.873 | $83.95 | 1.7% |
| ZS | 6.054 | $289.42 | 1.7% |
| MS | 10.382 | $168.66 | 1.7% |
| AMGN | 3.664 | $476.44 | 1.7% |
| ON | 25.197 | $68.99 | 1.7% |
| CURE | 9.529 | $154.97 | 1.5% |
| QCOM | 8.912 | $164.86 | 1.4% |
| PANW | 2.688 | $500.95 | 1.3% |
| ASTS | 44.535 | $27.83 | 1.2% |
| LABU | 3.546 | $233.76 | 0.8% |

## Orders queued for next open

SHY 43.0%, QBTS 4.6%, REGN 2.6%, DRN 2.2%, LULU 2.2%, CVX 2.2%, NKE 2.2%, VRTX 2.2%, ZS 2.2%, COP 2.2%, AXP 2.2%, ON 2.2%, PANW 2.2%, DE 2.2%, MELI 2.2%, TMO 2.2%, NEE 2.2%, HON 2.2%, ASTS 2.2%, IONQ 2.2%, SBUX 2.2%, AMGN 2.2%, MS 2.2%, FAS 2.0%, CURE 1.8%, AMAT 1.3%, LABU 1.0%, ADBE 0.2%
