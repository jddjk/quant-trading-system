# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 37 |  |  | -0.45% | -2.10 | -4.84% | $nan |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 36 | +5.01% | +3.58% | -2.75% | 1.57 | -6.38% | $105,013 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 37 | +1.38% | -0.31% | -0.45% | 0.48 | -7.72% | $101,380 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 10 | +1.21% | +0.79% | +5.15% | 5.14 | -0.86% | $101,207 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 10 | +1.21% | +0.79% | +5.15% | 5.14 | -0.86% | $101,207 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 10 | +1.17% | +0.84% | +5.15% | 1.97 | -2.26% | $101,167 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 37 | +1.16% | +0.03% | -0.45% | 0.45 | -8.49% | $101,156 |
| [macro_trend_tqqq_vix](macro_trend_tqqq_vix/REPORT.md) | 2026-12-28 | 3 | -0.81% | -1.06% | -1.21% | -24.82 | -0.81% | $99,190 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 37 | -1.27% | -3.02% | -0.45% | -0.30 | -6.74% | $98,734 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 37 | -1.54% | -2.90% | -0.45% | -0.55 | -6.60% | $98,457 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 37 | -2.77% | -4.27% | -0.45% | -0.83 | -8.09% | $97,234 |
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 37 |  |  | -0.45% | 0.16 | -8.75% | $nan |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 10 | -1.43% | -1.80% | +5.15% | -8.82 | -1.43% | $98,574 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 10 | -2.03% | -2.47% | +5.15% | -8.64 | -2.03% | $97,966 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 37 | -4.07% | -5.14% | -0.45% | -0.97 | -8.24% | $95,931 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 36 | -4.84% | -6.36% | -2.75% | -1.36 | -8.10% | $95,156 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 37 | -4.97% | -6.61% | -0.45% | -1.48 | -8.43% | $95,030 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 37 | -5.11% | -6.45% | -0.45% | -1.35 | -11.28% | $94,892 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 36 | -8.05% | -9.49% | -2.75% | -2.25 | -12.13% | $91,954 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 36 | -9.74% | -11.55% | -2.75% | -4.12 | -9.74% | $90,261 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 37 | -9.75% | -11.01% | -0.45% | -2.38 | -12.98% | $90,251 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 37 | -13.61% | -14.84% | -0.45% | -4.27 | -16.87% | $86,386 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 37 |  |  | -0.45% | 0.84 | -5.50% | $nan |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 37 | -6.66% | -8.41% | -0.45% | -1.20 | -11.73% | $93,339 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 36 | -11.79% | -13.51% | -2.75% | -4.20 | -13.22% | $88,212 |

## Strategy descriptions

* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **macro_trend_tqqq_vix**: Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from this account's start date. Needs --policy kr_retail_leveraged_index.
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
