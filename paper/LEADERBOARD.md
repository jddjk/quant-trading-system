# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 2 | +3.35% | +3.10% | +2.37% |  |  | $103,353 |
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 2 | +2.73% | +2.40% | +2.37% |  |  | $102,729 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 2 | +2.59% | +2.34% | +2.37% |  |  | $102,592 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 2 | +2.53% | +2.28% | +2.37% |  |  | $102,533 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 2 | +2.33% | +2.08% | +2.37% |  |  | $102,330 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 2 | +2.32% | +2.07% | +2.37% |  |  | $102,321 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 2 | +2.10% | +1.85% | +2.37% |  |  | $102,105 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 2 | +2.05% | +1.80% | +2.37% |  |  | $102,052 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 2 | +2.02% | +1.81% | +2.37% |  |  | $102,023 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 2 | +1.97% | +1.72% | +2.37% |  |  | $101,969 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 2 | +1.56% | +1.31% | +2.37% |  |  | $101,561 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 2 | +1.17% | +0.96% | +2.37% |  |  | $101,174 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 2 | +0.52% | +0.31% | +2.37% |  |  | $100,525 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 2 | +0.38% | +0.17% | +2.37% |  |  | $100,381 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |

## Strategy descriptions

* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
