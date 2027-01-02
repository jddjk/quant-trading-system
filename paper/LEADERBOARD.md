# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 38 | +4.91% | +2.42% | -1.29% | 1.51 | -8.75% | $104,913 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 37 | +4.25% | +2.56% | -3.58% | 1.41 | -6.38% | $104,249 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 38 | +2.93% | +0.83% | -1.29% | 1.26 | -6.74% | $102,932 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 38 | +0.59% | -1.07% | -1.29% | 0.35 | -7.72% | $100,594 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 11 | +0.52% | +0.19% | +4.25% | 1.40 | -2.89% | $100,515 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 38 | +0.38% | -2.41% | -1.29% | 0.39 | -5.50% | $100,381 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 38 | +0.32% | -0.88% | -1.29% | 0.27 | -8.49% | $100,319 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 11 | +0.26% | -0.16% | +4.25% | 2.11 | -1.79% | $100,258 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 11 | +0.26% | -0.16% | +4.25% | 2.11 | -1.79% | $100,258 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 38 | +0.10% | -1.10% | -1.29% | 0.21 | -8.24% | $100,098 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 38 | -0.68% | -2.67% | -1.29% | -0.11 | -7.35% | $99,316 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 37 | -1.33% | -3.02% | -3.58% | -0.32 | -6.37% | $98,666 |
| [macro_trend_tqqq_vix](macro_trend_tqqq_vix/REPORT.md) | 2026-12-28 | 4 | -1.91% | -2.16% | -2.05% | -29.41 | -1.91% | $98,089 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 11 | -2.47% | -2.84% | +4.25% | -10.45 | -2.47% | $97,525 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 38 | -2.49% | -4.60% | -1.29% | -0.35 | -8.73% | $97,509 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 38 | -2.54% | -3.88% | -1.29% | -0.81 | -6.60% | $97,465 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 38 | -3.09% | -4.59% | -1.29% | -3.04 | -4.71% | $96,905 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 11 | -3.51% | -3.94% | +4.25% | -10.23 | -3.51% | $96,490 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 38 | -3.88% | -5.37% | -1.29% | -3.11 | -4.84% | $96,117 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 37 | -4.65% | -6.26% | -3.58% | -1.43 | -10.47% | $95,346 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 38 | -6.04% | -7.38% | -1.29% | -1.63 | -11.20% | $93,962 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 38 | -6.21% | -7.54% | -1.29% | -1.56 | -11.28% | $93,794 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 37 | -6.34% | -8.33% | -3.58% | -3.39 | -7.66% | $93,660 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 37 | -8.47% | -10.35% | -3.58% | -3.42 | -11.22% | $91,533 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 38 | -14.80% | -16.01% | -1.29% | -4.52 | -17.01% | $85,203 |

## Strategy descriptions

* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **macro_trend_tqqq_vix**: Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from this account's start date. Needs --policy kr_retail_leveraged_index.
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
