# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 4 | +5.74% | +5.49% | +3.33% | 5.06 | -5.50% | $105,742 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 3 | +4.65% | +4.40% | +0.95% | 18.31 | +0.00% | $104,652 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 4 | +4.07% | +3.85% | +3.33% | 19.01 | -0.27% | $104,069 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 4 | +3.78% | +3.53% | +3.33% | 13.78 | -0.76% | $103,780 |
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 4 | +3.76% | +3.44% | +3.33% | 12.85 | -0.85% | $103,764 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 4 | +3.71% | +3.46% | +3.33% | 15.43 | -0.47% | $103,712 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 4 | +3.61% | +3.36% | +3.33% | 13.87 | -0.75% | $103,607 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 3 | +3.55% | +3.30% | +0.95% | 19.58 | +0.00% | $103,547 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 4 | +2.91% | +2.66% | +3.33% | 13.64 | -0.65% | $102,911 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 4 | +2.89% | +2.64% | +3.33% | 12.86 | -0.64% | $102,891 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 4 | +2.67% | +2.42% | +3.33% | 16.97 | -0.01% | $102,670 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 4 | +2.55% | +2.30% | +3.33% | 12.94 | -0.67% | $102,551 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 3 | +2.10% | +1.86% | +0.95% | 19.84 | +0.00% | $102,105 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 4 | +1.74% | +1.35% | +3.33% | 13.82 | -0.32% | $101,744 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 4 | +1.69% | +1.48% | +3.33% | 12.61 | -0.65% | $101,695 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 3 | +1.65% | +1.40% | +0.95% | 17.18 | +0.00% | $101,653 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 4 | +0.74% | +0.52% | +3.33% | 32.53 | -0.12% | $100,737 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 4 | +0.62% | +0.40% | +3.33% | 37.45 | -0.16% | $100,618 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 3 | -0.45% | -0.70% | +0.95% | -10.08 | -0.45% | $99,549 |

## Strategy descriptions

* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
