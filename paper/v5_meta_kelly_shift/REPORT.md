# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-23 |
**Trading days:** 33 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $101,048.32 (+1.05%)** | Cash $-4,373.38

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.0% | 8.6% | 12.8% | 0.70 | 1.00 | -5.5% | 1.56 |
| SPY | 0.2% | 1.7% | 26.5% | 0.19 | 0.31 | -9.4% | 0.18 |
| QQQ | 3.4% | 30.2% | 38.8% | 0.85 | 1.47 | -11.9% | 2.54 |
| 60/40 | -0.1% | -0.6% | 14.6% | 0.05 | 0.07 | -5.3% | -0.12 |
| EW universe | 3.0% | 26.5% | 29.4% | 0.92 | 1.71 | -10.8% | 2.46 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 15.7, VIX/VIX3M 0.82, SPY vs 200d +0.3%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 18.9
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 1003.636 | $81.08 | 80.5% |
| NKE | 65.735 | $33.01 | 2.1% |
| QCOM | 8.912 | $164.19 | 1.4% |
| CURE | 9.529 | $150.95 | 1.4% |
| DRN | 122.918 | $10.63 | 1.3% |
| LULU | 13.183 | $95.47 | 1.2% |
| MELI | 0.756 | $1,517.36 | 1.1% |
| ZS | 3.932 | $287.24 | 1.1% |
| DE | 1.765 | $638.08 | 1.1% |
| NEE | 13.362 | $83.53 | 1.1% |
| REGN | 1.063 | $1,043.34 | 1.1% |
| HON | 4.779 | $231.82 | 1.1% |
| AXP | 3.659 | $302.54 | 1.1% |
| COP | 8.169 | $135.37 | 1.1% |
| VRTX | 2.061 | $522.31 | 1.1% |
| ON | 15.526 | $69.32 | 1.1% |
| MS | 4.743 | $167.72 | 0.8% |
| AMGN | 1.526 | $473.88 | 0.7% |
| CVX | 3.464 | $208.50 | 0.7% |
| QBTS | 76.773 | $8.97 | 0.7% |
| ASTS | 23.972 | $28.56 | 0.7% |
| TMO | 0.928 | $719.78 | 0.7% |
| UBER | 10.191 | $61.22 | 0.6% |
| CAT | 0.689 | $586.40 | 0.4% |

## Orders queued for next open

SHY 57.8%, QBTS 3.7%, LULU 2.0%, DRN 1.9%, VRTX 1.7%, NKE 1.7%, AXP 1.7%, ZS 1.7%, CVX 1.7%, DE 1.7%, COP 1.7%, REGN 1.7%, MELI 1.7%, ON 1.7%, QCOM 1.7%, TMO 1.7%, HON 1.7%, NEE 1.7%, MS 1.7%, SBUX 1.7%, AMGN 1.7%, CURE 1.5%, PANW 1.3%, ASTS 1.3%, LABU 0.8%, ADBE 0.4%
