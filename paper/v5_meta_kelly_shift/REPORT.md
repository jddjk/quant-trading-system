# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-18 |
**Trading days:** 30 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $100,516.95 (+0.52%)** | Cash $2,913.55

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.5% | 4.6% | 13.4% | 0.58 | 0.88 | -5.5% | 0.83 |
| SPY | -1.1% | -9.0% | 27.5% | -0.10 | -0.16 | -9.4% | -0.96 |
| QQQ | 3.3% | 32.8% | 40.4% | 0.94 | 1.64 | -11.9% | 2.77 |
| 60/40 | -0.9% | -7.6% | 15.1% | -0.25 | -0.43 | -5.3% | -1.43 |
| EW universe | 2.8% | 27.5% | 30.8% | 0.99 | 1.90 | -10.8% | 2.55 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: none
* VIX 17.4, VIX/VIX3M 0.86, SPY vs 200d -0.9%,
  BOCPD short-run prob 0.03, shift (Mahalanobis^2) 16.4
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 819.775 | $81.11 | 66.2% |
| HON | 14.569 | $227.50 | 3.3% |
| DRN | 229.916 | $10.12 | 2.3% |
| COST | 2.114 | $1,041.02 | 2.2% |
| PFE | 83.596 | $25.79 | 2.1% |
| QBTS | 136.993 | $10.42 | 1.4% |
| CURE | 9.529 | $145.20 | 1.4% |
| ASTS | 47.115 | $28.12 | 1.3% |
| LULU | 13.183 | $90.66 | 1.2% |
| BKNG | 7.336 | $153.22 | 1.1% |
| ZS | 3.932 | $284.45 | 1.1% |
| ON | 15.526 | $71.80 | 1.1% |
| UBER | 18.466 | $59.83 | 1.1% |
| MELI | 0.756 | $1,456.64 | 1.1% |
| NEE | 13.362 | $82.24 | 1.1% |
| DE | 1.765 | $622.73 | 1.1% |
| CAT | 1.920 | $571.11 | 1.1% |
| VRTX | 2.061 | $524.96 | 1.1% |
| NKE | 32.899 | $31.75 | 1.0% |
| BA | 5.286 | $156.34 | 0.8% |
| MS | 4.743 | $168.21 | 0.8% |
| LABU | 3.050 | $240.23 | 0.7% |
| TMO | 0.928 | $712.39 | 0.7% |
| TJX | 4.717 | $140.01 | 0.7% |
| ISRG | 0.921 | $417.49 | 0.4% |
| INTU | 1.371 | $277.76 | 0.4% |
| RGTI | 26.856 | $13.21 | 0.4% |

## Orders queued for next open

SHY 64.3%, NKE 3.3%, HON 3.3%, DRN 2.3%, PFE 2.2%, SHOP 2.2%, CURE 1.9%, QBTS 1.3%, ASTS 1.2%, LULU 1.2%, MELI 1.2%, VRTX 1.1%, DE 1.1%, NEE 1.1%, ZS 1.1%, REGN 1.1%, UBER 1.1%, BKNG 1.1%, MS 1.1%, ON 1.1%, CAT 1.1%, TMO 1.1%, TJX 1.1%, LABU 1.0%, BA 0.8%, ISRG 0.4%, ADBE 0.2%, NOW 0.1%, GS 0.1%
