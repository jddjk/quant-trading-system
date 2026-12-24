# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-22 |
**Trading days:** 32 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $100,826.18 (+0.83%)** | Cash $917.88

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.8% | 6.9% | 13.0% | 0.58 | 0.85 | -5.5% | 1.26 |
| SPY | -0.6% | -4.6% | 26.8% | -0.03 | -0.05 | -9.4% | -0.49 |
| QQQ | 2.2% | 19.1% | 39.3% | 0.63 | 1.10 | -11.9% | 1.61 |
| 60/40 | -0.5% | -4.3% | 14.7% | -0.19 | -0.32 | -5.3% | -0.82 |
| EW universe | 2.4% | 21.6% | 29.9% | 0.79 | 1.48 | -10.8% | 2.00 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.5%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 20.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 828.457 | $81.07 | 66.6% |
| NKE | 103.826 | $32.62 | 3.4% |
| DRN | 229.916 | $10.35 | 2.4% |
| SHOP | 13.118 | $176.01 | 2.3% |
| QCOM | 13.614 | $161.79 | 2.2% |
| ASTS | 47.115 | $30.12 | 1.4% |
| CURE | 9.529 | $148.01 | 1.4% |
| QBTS | 136.993 | $9.38 | 1.3% |
| LULU | 13.183 | $91.71 | 1.2% |
| MELI | 0.756 | $1,508.90 | 1.1% |
| UBER | 18.466 | $60.92 | 1.1% |
| BKNG | 7.336 | $152.83 | 1.1% |
| DE | 1.765 | $630.77 | 1.1% |
| ZS | 3.932 | $282.74 | 1.1% |
| NEE | 13.362 | $83.04 | 1.1% |
| COP | 8.169 | $135.24 | 1.1% |
| CAT | 1.920 | $574.32 | 1.1% |
| AXP | 3.659 | $300.29 | 1.1% |
| REGN | 1.063 | $1,032.19 | 1.1% |
| HON | 4.779 | $229.11 | 1.1% |
| VRTX | 2.061 | $517.44 | 1.1% |
| ON | 15.526 | $68.06 | 1.0% |
| MS | 4.743 | $167.29 | 0.8% |
| LABU | 3.050 | $227.30 | 0.7% |
| TMO | 0.928 | $718.05 | 0.7% |
| TJX | 4.717 | $137.51 | 0.6% |

## Orders queued for next open

SHY 80.7%, NKE 2.1%, QCOM 1.4%, DRN 1.3%, CURE 1.0%, LULU 0.8%, MELI 0.8%, ZS 0.7%, QBTS 0.7%, VRTX 0.7%, DE 0.7%, REGN 0.7%, COP 0.7%, AXP 0.7%, CVX 0.7%, HON 0.7%, ON 0.7%, ASTS 0.7%, NEE 0.7%, TMO 0.7%, MS 0.7%, AMGN 0.7%, UBER 0.6%, CAT 0.4%, ADBE 0.2%, CRWD 0.1%
