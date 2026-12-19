# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 30 | +7.13% | +5.17% | -1.07% | 2.43 | -8.75% | $107,132 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 30 | +4.54% | +2.98% | -1.07% | 2.14 | -6.74% | $104,539 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 29 | +4.32% | +3.19% | -3.36% | 1.66 | -6.38% | $104,323 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 30 | +2.20% | +0.78% | -1.07% | 0.96 | -7.72% | $102,201 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 3 | +2.01% | +1.76% | +4.49% | 32.90 | +0.00% | $102,008 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 30 | +1.25% | +0.18% | -1.07% | 0.68 | -8.49% | $101,253 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 30 | +0.89% | -0.54% | -1.07% | 0.67 | -7.35% | $100,891 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 30 | +0.84% | -0.20% | -1.07% | 0.54 | -8.24% | $100,837 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 30 | +0.52% | -1.82% | -1.07% | 0.58 | -5.50% | $100,517 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 3 | +0.40% | +0.15% | +4.49% | 83.93 | +0.00% | $100,399 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 3 | +0.40% | +0.15% | +4.49% | 83.93 | +0.00% | $100,399 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 29 | -0.07% | -1.39% | -3.36% | 0.19 | -6.37% | $99,931 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 30 | -0.32% | -1.50% | -1.07% | 0.09 | -6.60% | $99,684 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 3 | -0.38% | -0.63% | +4.49% | 11.22 | -0.38% | $99,621 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 3 | -0.38% | -0.63% | +4.49% | 11.22 | -0.38% | $99,621 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 30 | -0.91% | -2.44% | -1.07% | 0.02 | -8.73% | $99,090 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 30 | -3.34% | -4.59% | -1.07% | -3.08 | -4.84% | $96,656 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 29 | -3.43% | -4.69% | -3.36% | -1.12 | -10.47% | $96,568 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 30 | -3.46% | -4.74% | -1.07% | -3.89 | -4.71% | $96,544 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 30 | -4.85% | -6.11% | -1.07% | -1.35 | -11.28% | $95,146 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 30 | -5.43% | -6.67% | -1.07% | -1.67 | -11.20% | $94,573 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 29 | -6.14% | -7.74% | -3.36% | -3.78 | -7.66% | $93,864 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 29 | -8.27% | -9.78% | -3.36% | -3.81 | -11.22% | $91,733 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 30 | -14.46% | -15.58% | -1.07% | -5.15 | -16.87% | $85,543 |

## Strategy descriptions

* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
