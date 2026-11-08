# Strategy comparison (walk-forward backtest, net of costs)

Period: 2016-01-04 to 2026-11-06. Same data, costs and execution model for every row.

![compare](compare_equity.png)

| Strategy | CAGR | Vol | Sharpe | Max DD | Calmar | Turnover/yr | IC |
|---|---|---|---|---|---|---|---|
| EW universe | 24.2% | 20.0% | 1.10 | -32.5% | 0.75 |  |  |
| v1_decile_lgbm | 16.2% | 14.5% | 0.98 | -26.7% | 0.61 | 17.70 | 0.04 |
| v2_residual_robust | 11.3% | 10.8% | 0.89 | -21.0% | 0.54 | 14.78 | -0.01 |
| QQQ | 18.8% | 22.3% | 0.81 | -35.1% | 0.54 |  |  |
| SPY | 14.6% | 17.7% | 0.75 | -33.7% | 0.43 |  |  |
| 60/40 | 9.2% | 10.5% | 0.74 | -21.3% | 0.43 |  |  |
| base_momentum_12_1 | 15.8% | 22.4% | 0.69 | -35.1% | 0.45 | 16.14 |  |
| base_regime_qqq | 10.1% | 15.2% | 0.60 | -31.0% | 0.33 | 6.81 |  |

IC is measured against raw-return deciles; for residual-target strategies (v2) it is not a like-for-like number.

Re-running on a fresh data download moved Sharpe ratios by up to ~0.1 (vendor price revisions change the trained trees); treat differences smaller than that as noise.

Backtests are biased upward (hindsight universe, design choices made knowing history). Use them to rank ideas; trust the forward paper accounts in `paper/` for the verdict.
