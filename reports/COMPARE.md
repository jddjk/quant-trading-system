# Strategy comparison (walk-forward backtest, net of costs)

Period: 2016-01-04 to 2026-11-06. Same data, costs and execution model for every row.

![compare](compare_equity.png)

| Strategy | CAGR | Vol | Sharpe | Max DD | Calmar | Turnover/yr | IC |
|---|---|---|---|---|---|---|---|
| EW universe | 24.2% | 20.0% | 1.10 | -32.5% | 0.75 |  |  |
| v2_residual_robust | 11.6% | 10.7% | 0.92 | -20.3% | 0.57 | 14.79 | -0.01 |
| v1_decile_lgbm | 14.7% | 14.6% | 0.89 | -28.8% | 0.51 | 17.80 | 0.04 |
| QQQ | 18.8% | 22.3% | 0.81 | -35.1% | 0.54 |  |  |
| SPY | 14.6% | 17.7% | 0.75 | -33.7% | 0.43 |  |  |
| 60/40 | 9.2% | 10.5% | 0.74 | -21.3% | 0.43 |  |  |
| base_momentum_12_1 | 15.8% | 22.4% | 0.69 | -35.1% | 0.45 | 16.14 |  |
| base_regime_qqq | 10.1% | 15.2% | 0.60 | -31.0% | 0.33 | 6.81 |  |

Backtests are biased upward (hindsight universe, design choices made knowing history). Use them to rank ideas; trust the forward paper accounts in `paper/` for the verdict.
