# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 33 | +6.68% | +4.71% | +0.21% | 2.10 | -8.75% | $106,679 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 32 | +4.94% | +3.78% | -2.11% | 1.68 | -6.38% | $104,942 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 33 | +4.28% | +2.70% | +0.21% | 1.82 | -6.74% | $104,283 |
| [v8_deep_ens_220_fee](v8_deep_ens_220_fee/REPORT.md) | 2026-12-16 | 6 | +2.43% | +2.10% | +5.84% | 6.93 | -1.38% | $102,432 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 33 | +1.99% | +0.85% | +0.21% | 0.79 | -8.49% | $101,992 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 33 | +1.75% | +0.62% | +0.21% | 0.72 | -8.24% | $101,752 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 33 | +1.74% | +0.30% | +0.21% | 0.68 | -7.72% | $101,740 |
| [v8_mix_stocks_tqqq](v8_mix_stocks_tqqq/REPORT.md) | 2026-12-16 | 6 | +1.48% | +1.06% | +5.84% | 13.33 | -0.01% | $101,482 |
| [v8_mix_lev150_tqqq](v8_mix_lev150_tqqq/REPORT.md) | 2026-12-16 | 6 | +1.48% | +1.06% | +5.84% | 13.33 | -0.01% | $101,482 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 33 | +1.06% | -0.44% | +0.21% | 0.58 | -7.35% | $101,059 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 33 | +1.05% | -1.42% | +0.21% | 0.70 | -5.50% | $101,048 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 32 | +0.47% | -1.13% | -2.11% | 0.28 | -6.37% | $100,469 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 33 | -0.38% | -1.56% | +0.21% | -0.06 | -6.60% | $99,618 |
| [macro_trend_tqqq](macro_trend_tqqq/REPORT.md) | 2026-12-16 | 6 | -0.42% | -0.67% | +5.84% | -4.42 | -0.45% | $99,584 |
| [macro_trend_tqqq_aggr](macro_trend_tqqq_aggr/REPORT.md) | 2026-12-16 | 6 | -0.42% | -0.67% | +5.84% | -4.42 | -0.45% | $99,584 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 33 | -0.59% | -2.19% | +0.21% | 0.03 | -8.73% | $99,410 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 33 | -2.56% | -3.84% | +0.21% | -2.41 | -4.84% | $97,441 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 33 | -2.67% | -3.98% | +0.21% | -3.09 | -4.71% | $97,332 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 32 | -2.91% | -4.43% | -2.11% | -0.97 | -10.47% | $97,088 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 33 | -4.19% | -5.53% | +0.21% | -1.24 | -11.20% | $95,810 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 33 | -4.26% | -5.61% | +0.21% | -1.16 | -11.28% | $95,737 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 32 | -6.02% | -7.91% | -2.11% | -3.74 | -7.66% | $93,981 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 32 | -8.15% | -9.94% | -2.11% | -3.72 | -11.22% | $91,847 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 33 | -13.36% | -14.59% | +0.21% | -4.51 | -16.87% | $86,638 |

## Strategy descriptions

* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v8_deep_ens_220_fee**: v5_deep_ens_220 with the 0.25% commission in its stock decisions: 40% stocks + 60% 3x theme ETFs (~220%).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v8_mix_stocks_tqqq**: 50% stock model (v7_adaptive_fee) + 50% leveraged-index trend (macro_trend_tqqq) in one account. Needs --policy kr_retail_leveraged_index.
* **v8_mix_lev150_tqqq**: 50% v7_adaptive_fee_lev150 + 50% macro_trend_tqqq in one account (highest return of the fee-aware mixes). Needs --policy kr_retail_leveraged_index.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **macro_trend_tqqq**: Leveraged ETFs only: TQQQ while the Nasdaq-100 is above its 200-day average, sized to 45% volatility; half size in stagflation; early half-size re-entry on disinflation; TMF / UGL as defence. No individual stocks, no margin. Needs --policy kr_retail_leveraged_index.
* **macro_trend_tqqq_aggr**: Aggressive macro_trend_tqqq: same rules, sized to 70% volatility (full TQQQ most of the time). Higher return, deeper drawdowns (reports/AGGRESSIVE_LETF.md). Needs --policy kr_retail_leveraged_index.
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
