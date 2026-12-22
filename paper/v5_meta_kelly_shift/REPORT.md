# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-21 |
**Trading days:** 31 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $100,997.05 (+1.00%)** | Cash $1,962.84

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.0% | 8.7% | 13.2% | 0.71 | 1.05 | -5.5% | 1.58 |
| SPY | -0.2% | -1.6% | 27.2% | 0.09 | 0.14 | -9.4% | -0.17 |
| QQQ | 3.5% | 33.7% | 39.7% | 0.92 | 1.56 | -11.9% | 2.84 |
| 60/40 | -0.3% | -2.8% | 15.0% | -0.07 | -0.12 | -5.3% | -0.52 |
| EW universe | 3.3% | 31.4% | 30.3% | 1.04 | 1.93 | -10.8% | 2.91 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.0, VIX/VIX3M 0.85, SPY vs 200d -0.1%,
  BOCPD short-run prob 0.04, shift (Mahalanobis^2) 15.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 799.463 | $81.05 | 64.2% |
| NKE | 103.826 | $32.39 | 3.3% |
| HON | 14.569 | $229.60 | 3.3% |
| DRN | 229.916 | $10.16 | 2.3% |
| SHOP | 13.118 | $173.65 | 2.3% |
| PFE | 83.596 | $26.11 | 2.2% |
| ASTS | 47.115 | $32.83 | 1.5% |
| QBTS | 136.993 | $10.49 | 1.4% |
| CURE | 9.529 | $147.00 | 1.4% |
| LULU | 13.183 | $89.94 | 1.2% |
| ZS | 3.932 | $286.19 | 1.1% |
| MELI | 0.756 | $1,488.75 | 1.1% |
| CAT | 1.920 | $581.44 | 1.1% |
| UBER | 18.466 | $60.42 | 1.1% |
| BKNG | 7.336 | $151.25 | 1.1% |
| DE | 1.765 | $627.04 | 1.1% |
| ON | 15.526 | $71.07 | 1.1% |
| NEE | 13.362 | $82.23 | 1.1% |
| REGN | 1.063 | $1,029.86 | 1.1% |
| VRTX | 2.061 | $524.14 | 1.1% |
| BA | 5.286 | $161.18 | 0.8% |
| MS | 4.743 | $168.40 | 0.8% |
| LABU | 3.050 | $238.66 | 0.7% |
| TMO | 0.928 | $721.57 | 0.7% |
| TJX | 4.717 | $136.33 | 0.6% |
| ISRG | 0.921 | $429.90 | 0.4% |

## Orders queued for next open

SHY 66.5%, NKE 3.3%, DRN 2.3%, SHOP 2.2%, QCOM 2.2%, CURE 1.9%, QBTS 1.3%, ASTS 1.2%, LULU 1.2%, VRTX 1.1%, MELI 1.1%, DE 1.1%, COP 1.1%, REGN 1.1%, ZS 1.1%, HON 1.1%, NEE 1.1%, AXP 1.1%, ON 1.1%, MS 1.1%, UBER 1.1%, TMO 1.1%, CAT 1.1%, BKNG 1.1%, LABU 1.0%, TJX 0.4%, ADBE 0.2%, GS 0.1%
