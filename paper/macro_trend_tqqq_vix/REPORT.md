# Paper account: `macro_trend_tqqq_vix`

Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from this account's start date. Needs --policy kr_retail_leveraged_index.

**Start:** 2026-12-28 with $100,000 (simulated) | **Last update:** 2026-12-29 |
**Trading days:** 2 | **Fingerprint:** `35e31e8c38b68a9e`

**NAV: $99,755.39 (-0.24%)** | Cash $-13.33

Fills are simulated at the next day's open with spread + impact costs, using real (unadjusted)
prices with dividends and splits applied. Rows are produced by the scheduled run each day
(see git history); nothing is back-filled.

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months**. Before that, differences are mostly noise.

## Regime: **BULL**

* Triggers: none
* VIX 15.6, VIX/VIX3M 0.84, SPY vs 200d +0.4%,
  BOCPD short-run prob 0.09, shift (Mahalanobis^2) 11.8
* Model trained through: n/a (no model)

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| SHY | 899.876 | $81.11 | 73.2% |
| TQQQ | 505.184 | $53.01 | 26.8% |

## Orders queued for next open

none
