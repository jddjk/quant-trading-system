# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 35 | +5.36% | +3.92% | -1.86% | 1.71 | -6.38% | $105,360 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 9 | +2.89% | +2.56% | +6.11% | 5.98 | -1.38% | $102,894 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 36 | +2.09% | +0.96% | +0.46% | 0.79 | -8.24% | $102,095 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 36 | +1.97% | +0.83% | +0.46% | 0.73 | -8.49% | $101,967 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 9 | +1.65% | +1.23% | +6.11% | 8.77 | -0.43% | $101,654 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 9 | +1.65% | +1.23% | +6.11% | 8.77 | -0.43% | $101,654 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 36 | +1.47% | -1.19% | +0.46% | 0.88 | -5.50% | $101,475 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 36 | +0.99% | -0.76% | +0.46% | 0.51 | -7.35% | $100,993 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 35 | +0.69% | -0.91% | -1.86% | 0.34 | -6.37% | $100,689 |
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 36 | +0.11% | -2.01% | +0.46% | 0.17 | -8.75% | $100,113 |
| [macro_trend_tqqq_vix](macro_trend_tqqq_vix/REPORT.md) | 2026-12-28 | 2 | -0.24% | -0.49% | -0.31% |  |  | $99,755 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 36 | -0.63% | -2.40% | +0.46% | -0.09 | -6.74% | $99,374 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 36 | -0.67% | -1.85% | +0.46% | -0.19 | -6.60% | $99,331 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 36 | -0.68% | -2.55% | +0.46% | 0.00 | -8.73% | $99,315 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 9 | -0.90% | -1.27% | +6.11% | -6.61 | -0.90% | $99,102 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 36 | -0.92% | -2.33% | +0.46% | -0.16 | -7.72% | $99,075 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 9 | -1.19% | -1.63% | +6.11% | -6.40 | -1.19% | $98,814 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 36 | -2.27% | -3.60% | +0.46% | -0.66 | -8.09% | $97,725 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 36 | -2.31% | -3.60% | +0.46% | -2.09 | -4.84% | $97,688 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 35 | -2.70% | -4.22% | -1.86% | -0.86 | -10.47% | $97,300 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 36 | -3.70% | -5.05% | +0.46% | -1.03 | -11.20% | $96,301 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 36 | -3.95% | -5.31% | +0.46% | -1.02 | -11.28% | $96,046 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 35 | -5.41% | -7.31% | -1.86% | -3.08 | -7.66% | $94,594 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 35 | -7.55% | -9.36% | -1.86% | -3.21 | -11.22% | $92,446 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 36 | -12.58% | -13.82% | +0.46% | -3.97 | -16.87% | $87,421 |

## Strategy descriptions

* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **macro_trend_tqqq_vix**: Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from this account's start date. Needs --policy kr_retail_leveraged_index.
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
