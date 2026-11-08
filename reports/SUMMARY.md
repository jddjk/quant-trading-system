# Interim summary: every strategy tested so far

Walk-forward backtests **2016-01-04 to 2026-11-06**, net of trading costs, same data and execution model for every
row; metrics computed uniformly (`python -m qts.analysis.summary`). "Max gross" = maximum market exposure.
"$100k ->" = ending value of $100,000.

| Strategy | Max gross | CAGR | Sharpe | Max DD | Calmar | CAGR 16-20 | CAGR 21-26 | Sharpe 21-26 | 2022 | COVID DD | $100k -> |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 regime bands + LightGBM (`v1_decile_lgbm`) | 95% | 16.2% | 0.98 | -26.7% | 0.61 | 23.1% | 10.8% | 0.65 | -19.6% | -10.3% | $506k |
| v2 v4-plan (IPCA, DRO, PID) (`v2_residual_robust`) | 95% | 11.3% | 0.89 | -21.0% | 0.54 | 14.5% | 8.8% | 0.69 | -17.1% | -8.3% | $318k |
| Baseline: 12-1 momentum (`base_momentum_12_1`) | 95% | 15.8% | 0.69 | -35.1% | 0.45 | 21.0% | 11.8% | 0.49 | -17.6% | -14.0% | $491k |
| Baseline: QQQ + regime bands (`base_regime_qqq`) | 95% | 10.1% | 0.60 | -31.0% | 0.33 | 14.3% | 6.9% | 0.39 | -28.0% | -11.1% | $284k |
| v3 ML, fully invested + trend (`v3_alpha_trend`) | 100% | 24.2% | 1.12 | -27.8% | 0.87 | 28.7% | 20.7% | 1.02 | -22.4% | -27.1% | $1.04M |
| v3 at 1.3x margin (`v3_alpha_trend_lev130`) | 130% | 29.7% | 1.11 | -34.4% | 0.86 | 36.0% | 24.9% | 0.97 | -28.0% | -30.3% | $1.67M |
| v3, hindsight-free universe | 100% | 20.3% | 1.05 | -27.2% | 0.74 | 25.2% | 16.3% | 0.98 | -8.8% | -27.2% | $737k |
| v4 risk tier 1 (2x ETFs) (`v4_risk1_130`) | 130% | 29.1% | 1.10 | -34.4% | 0.85 | 35.5% | 24.3% | 0.94 | -31.3% | -33.4% | $1.59M |
| v4 risk tier 2 (3x ETFs) (`v4_risk2_220`) | 220% | 30.6% | 0.93 | -49.2% | 0.62 | 40.8% | 23.0% | 0.73 | -46.0% | -39.2% | $1.80M |
| v4 risk tier 3 (all 3x) (`v4_risk3_300`) | 300% | 25.9% | 0.75 | -46.8% | 0.55 | 31.3% | 22.2% | 0.66 | -41.3% | -37.6% | $1.21M |
| v5 meta-Kelly + shift damping (`v5_meta_kelly_shift`) | 100% | 16.7% | 1.15 | -18.2% | 0.92 | 21.4% | 13.0% | 0.88 | -15.8% | -11.4% | $531k |
| v5 deep + LightGBM ensemble (`v5_deep_ens_100`) | 100% | 28.3% | 1.21 | -29.4% | 0.96 | 28.2% | 28.7% | 1.18 | -22.6% | -27.1% | $1.48M |
| v5 deep only (`v5_deep_100`) | 100% | 30.1% | 1.27 | -23.8% | 1.27 | 26.1% | 34.0% | 1.28 | -15.7% | -21.2% | $1.72M |
| v5 deep ensemble 130% (`v5_deep_ens_130`) | 130% | 33.4% | 1.21 | -41.3% | 0.81 | 37.8% | 30.0% | 1.05 | -36.9% | -33.1% | $2.25M |
| v5 deep ensemble 220% (`v5_deep_ens_220`) | 220% | 36.1% | 1.06 | -50.4% | 0.72 | 41.7% | 32.1% | 0.93 | -46.9% | -37.8% | $2.81M |
| QQQ (Nasdaq-100) | 100% | 18.8% | 0.81 | -35.1% | 0.54 | 24.5% | 14.4% | 0.64 | -32.6% | -28.6% | $646k |
| SPY (S&P 500) | 100% | 14.6% | 0.75 | -33.7% | 0.43 | 15.4% | 14.1% | 0.78 | -18.2% | -33.7% | $435k |
| 60/40 SPY/IEF | 100% | 9.2% | 0.74 | -21.3% | 0.43 | 11.3% | 7.7% | 0.62 | -16.7% | -18.9% | $260k |
| TQQQ buy & hold | 300% | 34.5% | 0.76 | -81.7% | 0.42 | 59.2% | 17.3% | 0.55 | -79.1% | -69.9% | $2.46M |

## Recommendation

| Use | Strategy | Why |
|---|---|---|
| **Primary candidate** | **`v5_deep_100`** | Best Sharpe (1.27) and Calmar (1.27) of everything tested, best in the most recent period (2021-26: 34%/yr, Sharpe 1.28), shallowest drawdown among the high-return strategies (-24%), and **no leverage needed**. |
| Robust companion / fallback | `v3_alpha_trend` | Simpler LightGBM model, checked on a hindsight-free universe (20%/yr), the most tested. If the deep model disappoints live, this is the fallback. |
| More return, more risk | `v5_deep_ens_130` | ~33%/yr with 130% exposure through 2x ETFs (no margin needed), but a -41% worst drawdown. |
| Smallest drawdowns | `v5_meta_kelly_shift` | -18% max drawdown and -16% in 2022, at ~17%/yr. |
| **Not recommended** | v4 / v5 at 220-300%, v1, v2, regime-only baseline | Above ~130% the extra return is small and drawdowns reach -50%. The regime-band strategies lost ~8%/yr to bad timing. |

**Caveats that apply to every number above**

1. **Hindsight:** the stock list was chosen in 2026. The hindsight-free check of v3 lost ~4 points/yr (24% -> 20%).
   Expect something similar for the others.
2. 2016-2026 was an exceptional decade for US tech. QQQ itself made 18.8%/yr.
3. The deep model is new: one random seed, not yet checked on the hindsight-free universe.
4. Live results usually come in below backtests.

**So the real decision should come from the paper accounts:** all 14 strategies started on 2026-11-06 (cloud) and
will run on your computer from the date you start the autopilot. Compare them after 6-12 months, against QQQ and
against each other, and pick from the top of that live table, not this one.
