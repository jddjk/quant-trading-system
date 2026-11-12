# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 3 | +2.11% | +1.87% | +1.99% | 10.14 | -0.47% | $102,114 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 3 | +2.05% | +1.80% | +1.99% | 15.34 | -0.01% | $102,046 |
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 3 | +1.85% | +1.53% | +1.99% | 7.68 | -0.85% | $101,854 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 3 | +1.76% | +1.51% | +1.99% | 8.04 | -0.76% | $101,756 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 3 | +1.74% | +1.53% | +1.99% | 11.88 | -0.27% | $101,745 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 3 | +1.67% | +1.42% | +1.99% | 8.62 | -0.64% | $101,672 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 3 | +1.56% | +1.31% | +1.99% | 7.87 | -0.75% | $101,557 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 3 | +1.44% | +1.19% | +1.99% | 8.29 | -0.65% | $101,437 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 3 | +1.29% | +1.04% | +1.99% | 8.01 | -0.67% | $101,288 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 3 | +1.23% | +0.90% | +1.99% | 11.36 | -0.32% | $101,234 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 2 | +0.63% | +0.39% | -0.37% |  |  | $100,630 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 3 | +0.52% | +0.31% | +1.99% | 6.62 | -0.65% | $100,520 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 2 | +0.50% | +0.26% | -0.37% |  |  | $100,496 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 3 | +0.40% | +0.19% | +1.99% | 24.29 | -0.12% | $100,404 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 3 | +0.22% | +0.01% | +1.99% | 26.24 | -0.16% | $100,222 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 2 | +0.20% | -0.04% | -0.37% |  |  | $100,200 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 2 | +0.01% | -0.24% | -0.37% |  |  | $100,015 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 2 | -0.32% | -0.57% | -0.37% |  |  | $99,675 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 3 | -2.33% | -2.57% | +1.99% | -2.32 | -5.50% | $97,666 |

## Strategy descriptions

* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
