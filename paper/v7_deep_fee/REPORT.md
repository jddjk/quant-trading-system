# Paper account: `v7_deep_fee`

v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).

**Start:** 2026-11-09 with $100,000 (simulated) | **Last update:** 2026-11-10 |
**Trading days:** 2 | **Fingerprint:** `ef3fbebb01361ace`

**NAV: $100,199.58 (+0.20%)** | Cash $5,931.98

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **TRANSITION**

* Triggers: BOCPD changepoint + falling market
* VIX 19.5, VIX/VIX3M 0.94, SPY vs 200d +3.0%,
  BOCPD short-run prob 0.95, shift (Mahalanobis^2) 9.4
* Model trained through: 2026-10-02

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| ZS | 29.025 | $194.92 | 5.6% |
| LULU | 49.964 | $110.37 | 5.5% |
| ON | 74.184 | $69.61 | 5.2% |
| SNOW | 17.219 | $295.76 | 5.1% |
| MU | 6.969 | $725.11 | 5.0% |
| FTNT | 40.816 | $123.57 | 5.0% |
| GE | 14.925 | $337.91 | 5.0% |
| CSCO | 51.372 | $98.15 | 5.0% |
| DDOG | 28.260 | $178.40 | 5.0% |
| PANW | 15.401 | $326.36 | 5.0% |
| CRWD | 22.250 | $225.76 | 5.0% |
| REGN | 5.462 | $916.06 | 5.0% |
| DE | 7.271 | $687.64 | 5.0% |
| CL | 50.803 | $98.09 | 5.0% |
| TMO | 6.930 | $718.20 | 5.0% |
| MELI | 3.307 | $1,490.24 | 4.9% |
| NKE | 126.904 | $38.67 | 4.9% |
| ISRG | 10.858 | $450.04 | 4.9% |
| ETN | 8.127 | $354.22 | 2.9% |

## Orders queued for next open

none
