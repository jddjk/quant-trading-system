# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-31 |
**Trading days:** 38 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $100,381.16 (+0.38%)** | Cash $763.07

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.4% | 2.6% | 12.2% | 0.39 | 0.56 | -5.5% | 0.48 |
| SPY | -1.3% | -8.5% | 24.9% | -0.17 | -0.26 | -9.4% | -0.91 |
| QQQ | 1.2% | 8.1% | 36.2% | 0.43 | 0.72 | -11.9% | 0.69 |
| 60/40 | -1.5% | -9.6% | 13.9% | -0.53 | -0.89 | -5.3% | -1.81 |
| EW universe | 1.6% | 11.8% | 27.6% | 0.58 | 1.00 | -10.8% | 1.09 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: SPY below 200d MA
* VIX 17.7, VIX/VIX3M 0.89, SPY vs 200d -1.5%,
  BOCPD short-run prob 0.10, shift (Mahalanobis^2) 13.7
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 901.791 | $80.92 | 72.7% |
| UBER | 37.430 | $58.37 | 2.2% |
| DRN | 175.074 | $9.88 | 1.7% |
| CURE | 9.529 | $150.27 | 1.4% |
| REGN | 1.303 | $1,026.73 | 1.3% |
| GD | 3.407 | $380.81 | 1.3% |
| LULU | 11.293 | $98.66 | 1.1% |
| MELI | 0.749 | $1,478.85 | 1.1% |
| NKE | 34.022 | $32.44 | 1.1% |
| CVX | 5.091 | $215.87 | 1.1% |
| VRTX | 2.130 | $512.51 | 1.1% |
| TMO | 1.514 | $720.36 | 1.1% |
| AMGN | 2.318 | $470.33 | 1.1% |
| COP | 7.814 | $139.42 | 1.1% |
| GILD | 6.647 | $163.84 | 1.1% |
| ON | 16.601 | $65.46 | 1.1% |
| NEE | 13.189 | $82.25 | 1.1% |
| SBUX | 10.240 | $105.71 | 1.1% |
| ZS | 3.584 | $301.12 | 1.1% |
| HON | 4.724 | $227.27 | 1.1% |
| PANW | 2.080 | $514.17 | 1.1% |
| QBTS | 126.279 | $8.45 | 1.1% |
| MU | 1.419 | $680.03 | 1.0% |
| AXP | 0.938 | $298.79 | 0.3% |

## Orders queued for next open

SHY 74.3%, UBER 2.2%, CURE 1.7%, REGN 1.3%, ZS 1.1%, LULU 1.1%, NKE 1.1%, QBTS 1.1%, NEE 1.1%, COP 1.1%, GD 1.1%, GILD 1.1%, MELI 1.1%, CVX 1.1%, HON 1.1%, AMGN 1.1%, TMO 1.1%, ON 1.1%, BKNG 1.1%, SBUX 1.1%, PANW 1.1%, MU 1.0%, ISRG 0.9%, AXP 0.1%
