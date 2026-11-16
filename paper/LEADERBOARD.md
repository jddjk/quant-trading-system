# Paper-trading leaderboard

Every strategy trades its own simulated $100,000 account with identical data, costs and execution.
Accounts started on different dates are not directly comparable; compare each to SPY over its own period.

'After 0.25% fee' deducts Toss's standard US commission from every simulated trade.

| Strategy | Since | Days | Return | After 0.25% fee | SPY same period | Sharpe | Max DD | NAV |
|---|---|---|---|---|---|---|---|---|
<<<<<<< HEAD
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 1 | +0.00% | +0.00% | +0.00% |  |  | $100,000 |

## Strategy descriptions

* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
=======
| [v5_deep_100](v5_deep_100/REPORT.md) | 2026-11-06 | 6 | +3.51% | +3.26% | +2.59% | 2.83 | -5.50% | $103,511 |
| [v3_alpha_trend_lev130](v3_alpha_trend_lev130/REPORT.md) | 2026-11-06 | 6 | +2.40% | +2.07% | +2.59% | 5.75 | -1.32% | $102,395 |
| [base_momentum_12_1](base_momentum_12_1/REPORT.md) | 2026-11-06 | 6 | +2.21% | +1.99% | +2.59% | 5.67 | -1.79% | $102,206 |
| [v5_deep_ens_100](v5_deep_ens_100/REPORT.md) | 2026-11-06 | 6 | +2.13% | +1.88% | +2.59% | 5.38 | -1.59% | $102,127 |
| [v5_deep_ens_130](v5_deep_ens_130/REPORT.md) | 2026-11-06 | 6 | +1.88% | +1.51% | +2.59% | 5.01 | -1.66% | $101,883 |
| [v3_alpha_trend](v3_alpha_trend/REPORT.md) | 2026-11-06 | 6 | +1.87% | +1.62% | +2.59% | 6.20 | -1.01% | $101,868 |
| [v5_deep_ens_220](v5_deep_ens_220/REPORT.md) | 2026-11-06 | 6 | +1.62% | +1.27% | +2.59% | 4.15 | -2.03% | $101,624 |
| [v4_risk1_130](v4_risk1_130/REPORT.md) | 2026-11-06 | 6 | +1.17% | +0.81% | +2.59% | 4.45 | -1.34% | $101,174 |
| [v4_risk2_220](v4_risk2_220/REPORT.md) | 2026-11-06 | 6 | +0.91% | +0.58% | +2.59% | 2.98 | -2.16% | $100,909 |
| [v5_meta_kelly_shift](v5_meta_kelly_shift/REPORT.md) | 2026-11-06 | 6 | +0.57% | +0.06% | +2.59% | 3.96 | -1.16% | $100,566 |
| [base_regime_qqq](base_regime_qqq/REPORT.md) | 2026-11-06 | 6 | +0.52% | +0.31% | +2.59% | 3.82 | -1.16% | $100,519 |
| [v4_risk3_300](v4_risk3_300/REPORT.md) | 2026-11-06 | 6 | +0.49% | +0.13% | +2.59% | 2.27 | -2.41% | $100,490 |
| [v2_residual_robust](v2_residual_robust/REPORT.md) | 2026-11-06 | 6 | +0.47% | +0.25% | +2.59% | 9.64 | -0.56% | $100,466 |
| [v1_decile_lgbm](v1_decile_lgbm/REPORT.md) | 2026-11-06 | 6 | -0.16% | -0.37% | +2.59% | 3.34 | -0.77% | $99,840 |
| [v6_adaptive_lev150](v6_adaptive_lev150/REPORT.md) | 2026-11-09 | 5 | -0.74% | -0.99% | +0.22% | -0.58 | -2.35% | $99,262 |
| [v7_adaptive_fee_lev150](v7_adaptive_fee_lev150/REPORT.md) | 2026-11-09 | 5 | -1.27% | -1.51% | +0.22% | -0.70 | -5.66% | $98,727 |
| [v6_adaptive_100](v6_adaptive_100/REPORT.md) | 2026-11-09 | 5 | -2.00% | -2.24% | +0.22% | -6.83 | -2.29% | $98,005 |
| [v7_adaptive_fee](v7_adaptive_fee/REPORT.md) | 2026-11-09 | 5 | -2.71% | -2.94% | +0.22% | -2.51 | -6.04% | $97,291 |
| [v7_deep_fee](v7_deep_fee/REPORT.md) | 2026-11-09 | 5 | -4.41% | -4.64% | +0.22% | -4.54 | -6.38% | $95,587 |

## Strategy descriptions

* **v5_deep_100**: Deep model only (no LightGBM blend); fully invested + 200-day trend insurance.
* **v3_alpha_trend_lev130**: v3_alpha_trend at 1.3x gross exposure on margin (T-bill + 1.5% financing); 0.65x while the trend filter is on. Higher return target, deeper drawdowns.
* **base_momentum_12_1**: Baseline: 12-1 momentum top-20 equal weight with the same regime bands (no ML).
* **v5_deep_ens_100**: Deep model (RevIN + temporal transformer + market-gated FiLM + cross-stock attention, incremental fine-tuning) blended online with LightGBM by recent realised IC; fully invested + 200-day trend insurance.
* **v5_deep_ens_130**: Deep ensemble stock book 70% + 2x theme ETFs 30% (~130% exposure).
* **v3_alpha_trend**: v1's ML stock selection, fully invested (no regime bands, no bonds); slow insurance: exposure halved into SHY only while SPY and QQQ are both below their 200-day averages. Built from reports/DIAGNOSTICS.md.
* **v5_deep_ens_220**: HIGHEST-RETURN TIER: deep ensemble stock book 40% + 3x theme ETFs 60% (~220%). Expect -50% drawdowns.
* **v4_risk1_130**: RISK TIER 1: 70% ML stock book + 30% in 2x leveraged theme ETFs (up to 5 themes, trend-filtered). Max gross exposure ~130% without a margin account.
* **v4_risk2_220**: RISK TIER 2: 40% ML stock book + 60% in 3x leveraged theme ETFs. Max gross exposure ~220%.
* **v5_meta_kelly_shift**: Plan-v5 meta-allocator, made realistic: quarter-Kelly (mu/sigma^2) capital across 4 daily sleeves (v3 ML core, 2x theme ETFs, lead-lag OU, squeeze breakout), damped by the distribution-shift score. Goal: higher Sharpe and shallower drawdowns, not maximum return.
* **base_regime_qqq**: Baseline: QQQ for the equity sleeve, same regime bands (regime engine only).
* **v4_risk3_300**: RISK TIER 3 (extreme): 100% in 3x leveraged theme ETFs, trend-filtered rotation across up to 5 themes. Max gross exposure ~300%. Can lose most of its value quickly.
* **v2_residual_robust**: v4-plan upgrades feasible on daily data: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO penalty scaled by distribution shift, Conformal PID calibration.
* **v1_decile_lgbm**: Original MVP: LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands.
* **v6_adaptive_lev150**: As v6_adaptive_100, but in a confirmed bull market 25% goes to TQQQ (3x Nasdaq-100) for ~150% exposure. Needs --policy kr_retail_leveraged_index (Korean leveraged-ETF course + deposit).
* **v7_adaptive_fee_lev150**: v7_adaptive_fee + 25% TQQQ in confirmed bull markets (~150%).
* **v6_adaptive_100**: Deep model + market-state exposure: bull 100% concentrated, sideways 90%, bear 45% (rest T-bills/cash); sector money-flow tilt; live news-sentiment tilt. No leverage (Korean retail basic policy).
* **v7_adaptive_fee**: Deep model + market-state exposure (bull 100% / sideways 90% / bear 45%), 0.25% commission in the optimizer, live news tilt. Sector flow shown but not traded (it raised drawdowns in v6 tests).
* **v7_deep_fee**: v5_deep_100 with Toss's 0.25% commission in the optimizer (trades less).
>>>>>>> ea19594abf06cbacb8841d85ffcfd04e7c3b6841
