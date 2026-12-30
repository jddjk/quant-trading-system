# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 35 | +6.94% | +4.68% | +0.77% | 2.09 | -8.75% | $106,943 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 34 | +5.31% | +3.88% | -1.55% | 1.72 | -6.38% | $105,312 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 35 | +4.50% | +2.64% | +0.77% | 1.83 | -6.74% | $104,503 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 8 | +3.12% | +2.79% | +6.44% | 6.96 | -1.38% | $103,123 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 35 | +2.29% | +1.14% | +0.77% | 0.86 | -8.24% | $102,285 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 35 | +2.22% | +1.08% | +0.77% | 0.82 | -8.49% | $102,225 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 35 | +2.02% | +0.57% | +0.77% | 0.73 | -7.72% | $102,015 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 8 | +1.96% | +1.54% | +6.44% | 12.49 | -0.13% | $101,960 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 8 | +1.96% | +1.54% | +6.44% | 12.49 | -0.13% | $101,960 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 35 | +1.24% | -1.40% | +0.77% | 0.75 | -5.50% | $101,241 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 35 | +1.14% | -0.61% | +0.77% | 0.58 | -7.35% | $101,143 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 34 | +0.82% | -0.78% | -1.55% | 0.39 | -6.37% | $100,824 |
| [macro_trend_tqqq_vix](macro_trend_tqqq_vix/REPORT.md) | 2026-12-28 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 35 | -0.31% | -1.49% | +0.77% | -0.05 | -6.60% | $99,689 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 8 | -0.41% | -0.79% | +6.44% | -3.51 | -0.45% | $99,586 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 35 | -0.42% | -2.29% | +0.77% | 0.06 | -8.73% | $99,579 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 8 | -0.44% | -0.89% | +6.44% | -3.03 | -0.45% | $99,559 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 35 | -2.11% | -3.41% | +0.77% | -1.94 | -4.84% | $97,887 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 35 | -2.25% | -8.67% | +0.77% | -3.62 | -8.09% | $97,752 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 34 | -2.57% | -4.10% | -1.55% | -0.83 | -10.47% | $97,430 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 35 | -3.48% | -4.83% | +0.77% | -0.98 | -11.20% | $96,520 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 35 | -3.64% | -5.00% | +0.77% | -0.95 | -11.28% | $96,358 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 34 | -5.71% | -7.61% | -1.55% | -3.33 | -7.66% | $94,290 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 34 | -7.85% | -9.65% | -1.55% | -3.41 | -11.22% | $92,149 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 35 | -12.26% | -13.51% | +0.77% | -3.92 | -16.87% | $87,738 |

## Strategy descriptions

* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **macro_trend_tqqq_vix**: Forward test: macro_trend_tqqq with the VIX's 13-week change in place of the NFCI, whose history is revised (reports/macro_letf/NFCI_CHECK.md). Compare with macro_trend_tqqq from this account's start date. Needs --policy kr_retail_leveraged_index.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
