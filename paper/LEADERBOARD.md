# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 29 | +5.46% | +3.53% | -2.20% | 1.89 | -8.75% | $105,458 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 28 | +3.75% | +2.62% | -4.46% | 1.40 | -6.38% | $103,747 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 29 | +3.53% | +1.98% | -2.20% | 1.64 | -6.74% | $103,530 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 29 | +1.74% | +0.32% | -2.20% | 0.72 | -7.72% | $101,738 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 2 | +1.49% | +1.24% | +3.30% |  |  | $101,491 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 2 | +0.33% | +0.08% | +3.30% |  |  | $100,326 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 2 | +0.33% | +0.08% | +3.30% |  |  | $100,326 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 29 | +0.32% | -1.10% | -2.20% | 0.25 | -7.35% | $100,323 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 29 | +0.16% | -2.09% | -2.20% | 0.18 | -5.50% | $100,160 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 2 | -0.07% | -0.32% | +3.30% |  |  | $99,928 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 2 | -0.07% | -0.32% | +3.30% |  |  | $99,928 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 29 | -0.11% | -1.14% | -2.20% | 0.07 | -8.24% | $99,893 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 28 | -0.30% | -1.62% | -4.46% | -0.03 | -6.37% | $99,696 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 29 | -0.45% | -1.50% | -2.20% | -0.06 | -8.49% | $99,552 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 29 | -1.02% | -2.19% | -2.20% | -0.36 | -6.60% | $98,985 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 29 | -1.39% | -2.92% | -2.20% | -0.18 | -8.73% | $98,610 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 28 | -3.66% | -4.91% | -4.46% | -1.36 | -10.47% | $96,341 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 29 | -3.67% | -4.91% | -2.20% | -3.94 | -4.84% | $96,332 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 29 | -3.85% | -5.14% | -2.20% | -5.21 | -4.71% | $96,145 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 29 | -5.96% | -7.20% | -2.20% | -2.02 | -11.20% | $94,036 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 29 | -6.30% | -7.53% | -2.20% | -2.02 | -11.28% | $93,705 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 28 | -6.82% | -8.42% | -4.46% | -4.70 | -7.66% | $93,176 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 28 | -8.94% | -10.44% | -4.46% | -4.48 | -11.22% | $91,060 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 29 | -14.33% | -15.45% | -2.20% | -5.31 | -16.87% | $85,673 |

## Strategy descriptions

* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
