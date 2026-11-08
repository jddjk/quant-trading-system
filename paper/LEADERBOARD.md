# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

| Strategy | Since | Days | Return | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 1 | +0.00% | +0.00% |  |  | $100,000 |

## Strategy descriptions

* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
