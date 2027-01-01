# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-12-30 |
**Trading days:** 37 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $nan (+nan%)** | Cash $nan

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 1.5% | 10.8% | 12.1% | 0.84 | 1.15 | -5.5% | 1.96 |
| SPY | -0.4% | -3.1% | 25.1% | -0.02 | -0.03 | -9.4% | -0.33 |
| QQQ | 2.2% | 16.8% | 36.6% | 0.58 | 0.97 | -11.9% | 1.41 |
| 60/40 | -0.6% | -3.9% | 13.9% | -0.23 | -0.39 | -5.3% | -0.73 |
| EW universe | 2.6% | 19.3% | 27.9% | 0.73 | 1.26 | -10.8% | 1.78 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 16.8, VIX/VIX3M 0.88, SPY vs 200d -0.6%,
  BOCPD short-run prob 0.08, shift (Mahalanobis^2) 11.2
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| TMO | nan | $724.79 | nan% |
| CURE | nan | $152.83 | nan% |
| LULU | nan | $97.86 | nan% |
| SHY | nan | $81.15 | nan% |
| MELI | nan | $1,465.02 | nan% |
| ZS | nan | $304.39 | nan% |
| NKE | nan | $32.47 | nan% |
| QBTS | nan | $8.81 | nan% |
| VRTX | nan | $513.85 | nan% |
| NEE | nan | $83.12 | nan% |
| ON | nan | $66.52 | nan% |
| ASTS | nan | $25.19 | nan% |
| DE | nan | $627.68 | nan% |
| DRN | nan | $10.30 | nan% |
| REGN | nan | $1,038.25 | nan% |
| AXP | nan | $301.47 | nan% |
| COP | nan | $138.39 | nan% |
| AMGN | nan | $472.89 | nan% |
| CVX | nan | $213.12 | nan% |
| PANW | nan | $522.92 | nan% |
| SBUX | nan | $107.37 | nan% |
| AMAT | nan | $291.13 | nan% |
| FAS | nan | $151.02 | nan% |
| IONQ | nan | $33.92 | nan% |
| MU | nan | $698.22 | nan% |
| GILD | nan | $164.59 | nan% |
| GD | nan | $382.86 | nan% |
| UBER | nan | $58.27 | nan% |

## Orders queued for next open

SHY 72.6%, UBER 2.2%, DRN 1.9%, CURE 1.6%, REGN 1.3%, GD 1.3%, ZS 1.1%, NKE 1.1%, LULU 1.1%, COP 1.1%, NEE 1.1%, CVX 1.1%, MELI 1.1%, QBTS 1.1%, PANW 1.1%, ON 1.1%, VRTX 1.1%, TMO 1.1%, GILD 1.1%, AMGN 1.1%, AXP 1.1%, SBUX 1.1%, MU 1.0%, BKNG 0.7%
