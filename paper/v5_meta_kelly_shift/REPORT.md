# Paper account: `v5_meta_kelly_shift`

Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.

**Start:** 2026-11-06 with $100,000 (simulated) | **Last update:** 2026-11-13 |
**Trading days:** 6 | **Fingerprint:** `e6d8c3dcbb437fed`

**NAV: $100,565.67 (+0.57%)** | Cash $-1,247.01

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 0.6% | 32.9% | 15.8% | 3.96 | 6.47 | -1.2% | 28.40 |
| SPY | 2.6% | 263.7% | 20.0% | 8.35 | 53.88 | -0.7% | 368.31 |
| QQQ | 3.6% | 502.0% | 33.0% | 6.62 | 22.50 | -1.5% | 330.40 |
| 60/40 | 0.8% | 46.8% | 14.0% | 5.28 | 77.37 | -0.8% | 56.87 |
| EW universe | 3.2% | 398.3% | 27.6% | 7.22 | 75.44 | -1.3% | 305.43 |

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 19.3, VIX/VIX3M 0.94, SPY vs 200d +3.4%,
  BOCPD short-run prob 0.53, shift (Mahalanobis^2) 5.1
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 415.948 | $81.17 | 33.6% |
| NVDA | 27.163 | $162.85 | 4.4% |
| TMO | 6.263 | $700.22 | 4.4% |
| RGTI | 410.965 | $10.33 | 4.2% |
| MCHP | 54.872 | $61.68 | 3.4% |
| SSO | 41.622 | $67.05 | 2.8% |
| SNOW | 8.980 | $298.70 | 2.7% |
| PANW | 7.782 | $322.66 | 2.5% |
| ZS | 12.909 | $193.22 | 2.5% |
| LULU | 22.031 | $105.65 | 2.3% |
| REGN | 2.357 | $955.47 | 2.2% |
| DDOG | 12.179 | $184.46 | 2.2% |
| QBTS | 227.243 | $9.84 | 2.2% |
| CL | 22.354 | $99.67 | 2.2% |
| LMT | 3.704 | $596.04 | 2.2% |
| V | 5.185 | $425.76 | 2.2% |
| MSFT | 4.207 | $523.88 | 2.2% |
| FAS | 12.010 | $181.54 | 2.2% |
| UNP | 7.190 | $302.44 | 2.2% |
| DRN | 210.224 | $10.31 | 2.2% |
| MRK | 14.652 | $147.76 | 2.2% |
| META | 3.445 | $623.61 | 2.1% |
| ETN | 6.085 | $352.97 | 2.1% |
| FTNT | 16.717 | $127.22 | 2.1% |
| IONQ | 68.153 | $30.86 | 2.1% |
| BKNG | 12.138 | $159.58 | 1.9% |
| NEE | 22.550 | $85.12 | 1.9% |
| CURE | 10.177 | $177.38 | 1.8% |
| ADBE | 1.431 | $243.08 | 0.3% |

## Orders queued for next open

SHY 37.8%, TMO 4.3%, SSO 2.8%, MRK 2.7%, VZ 2.5%, LULU 2.5%, IBM 2.4%, REGN 2.2%, CL 2.2%, UNP 2.2%, FTNT 2.2%, ETN 2.2%, NVDA 2.2%, MCHP 2.2%, BKNG 2.2%, GE 2.2%, LMT 2.2%, V 2.2%, MDLZ 2.2%, PFE 2.2%, MSFT 2.2%, IONQ 2.2%, RGTI 2.2%, QBTS 2.2%, DRN 1.8%, FAS 1.7%, CURE 1.6%, CSCO 1.2%, GOOGL 0.9%, NEE 0.6%, HON 0.4%
