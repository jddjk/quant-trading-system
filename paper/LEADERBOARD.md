# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 34 | +7.56% | +5.28% | +1.00% | 2.29 | -8.75% | $107,559 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 33 | +5.72% | +4.28% | -1.33% | 1.86 | -6.38% | $105,719 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 34 | +4.96% | +3.09% | +1.00% | 2.03 | -6.74% | $104,961 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 7 | +3.50% | +3.17% | +6.68% | 8.75 | -1.38% | $103,501 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 34 | +2.69% | +1.55% | +1.00% | 0.98 | -8.49% | $102,695 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 34 | +2.48% | +1.34% | +1.00% | 0.93 | -8.24% | $102,479 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 7 | +2.09% | +1.66% | +6.68% | 15.98 | -0.01% | $102,088 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 7 | +2.09% | +1.66% | +6.68% | 15.98 | -0.01% | $102,088 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 34 | +1.67% | -0.09% | +1.00% | 0.82 | -7.35% | $101,673 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 34 | +1.65% | +0.21% | +1.00% | 0.62 | -7.72% | $101,653 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 34 | +1.46% | -1.12% | +1.00% | 0.88 | -5.50% | $101,460 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 33 | +1.13% | -0.48% | -1.33% | 0.50 | -6.37% | $101,126 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 34 | +0.11% | -1.77% | +1.00% | 0.18 | -8.73% | $100,110 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 7 | -0.08% | -0.53% | +6.68% | 0.66 | -0.45% | $99,921 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 34 | -0.14% | -1.33% | +1.00% | 0.01 | -6.60% | $99,856 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 7 | -0.18% | -0.56% | +6.68% | -0.76 | -0.45% | $99,822 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 34 | -2.20% | -3.49% | +1.00% | -2.07 | -4.84% | $97,801 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 33 | -2.28% | -3.81% | -1.33% | -0.74 | -10.47% | $97,723 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 34 | -2.33% | -3.65% | +1.00% | -2.68 | -4.71% | $97,673 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 34 | -3.26% | -4.62% | +1.00% | -0.93 | -11.20% | $96,737 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 34 | -3.35% | -4.72% | +1.00% | -0.88 | -11.28% | $96,648 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 33 | -5.06% | -6.97% | -1.33% | -3.01 | -7.66% | $94,943 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 33 | -7.21% | -9.02% | -1.33% | -3.18 | -11.22% | $92,787 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 34 | -12.22% | -13.47% | +1.00% | -3.97 | -16.87% | $87,781 |

## Strategy descriptions

* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
