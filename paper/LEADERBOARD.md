# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 28 | +3.54% | +1.64% | -5.32% | 1.27 | -8.75% | $103,538 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 27 | +2.65% | +1.53% | -7.51% | 0.99 | -6.38% | $102,645 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 28 | +2.10% | +0.57% | -5.32% | 0.98 | -6.74% | $102,097 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 28 | -0.21% | -1.60% | -5.32% | -0.02 | -7.72% | $99,786 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 28 | -0.22% | -2.41% | -5.32% | -0.18 | -5.50% | $99,777 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 28 | -0.85% | -2.26% | -5.32% | -0.44 | -7.35% | $99,149 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 27 | -0.97% | -2.28% | -7.51% | -0.40 | -6.37% | $99,031 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 28 | -2.20% | -3.72% | -5.32% | -0.44 | -8.73% | $97,797 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 28 | -2.67% | -3.67% | -5.32% | -1.10 | -8.24% | $97,333 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 28 | -2.91% | -4.06% | -5.32% | -1.43 | -6.60% | $97,089 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 28 | -3.01% | -4.03% | -5.32% | -1.24 | -8.49% | $96,994 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 28 | -4.01% | -5.29% | -5.32% | -5.90 | -4.71% | $95,990 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 28 | -4.25% | -5.49% | -5.32% | -5.16 | -4.84% | $95,750 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 27 | -4.30% | -5.55% | -7.51% | -1.73 | -10.47% | $95,698 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 27 | -7.66% | -9.24% | -7.51% | -5.81 | -7.66% | $92,340 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 28 | -7.80% | -9.01% | -5.32% | -2.94 | -11.20% | $92,199 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 28 | -8.41% | -9.62% | -5.32% | -3.04 | -11.28% | $91,588 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 27 | -9.76% | -11.24% | -7.51% | -5.24 | -11.22% | $90,244 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 28 | -14.65% | -15.77% | -5.32% | -5.66 | -16.87% | $85,349 |

## Strategy descriptions

* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
