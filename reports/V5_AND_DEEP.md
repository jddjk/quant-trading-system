# Plan v5 (made realistic) and the deep-learning strategies

Walk-forward backtests 2016-01-04 to 2026-11-06, same data, costs and execution as every other strategy.
Reproduce: `python -m qts.analysis.evaluate --set v5` and `--set deep`. Plan review: `docs/PLAN_V5_REVIEW.md`.

![v5](deep_eval/v5_deep_equity.png)

## Part 1: plan v5 adapted to daily data, aiming for a slightly higher Sharpe via distribution shift

| | CAGR | Sharpe | Max DD | Calmar | Sharpe 16-20 | Sharpe 21-26 |
|---|---|---|---|---|---|---|
| v3_alpha_trend (reference) | 24.2% | 1.12 | -27.8% | 0.87 | 1.25 | 1.02 |
| S3 lead-lag + OU (daily, standalone) | 10.5% | 0.57 | -35.7% | 0.30 | 0.20 | 0.92 |
| S2 squeeze breakout + chandelier stop (standalone) | 10.5% | 0.98 | **-8.3%** | **1.26** | 1.06 | 0.95 |
| v3 + v5 features (Levy area, lead-lag, reversal) | 23.9% | 1.11 | -29.4% | 0.81 | 1.27 | 0.97 |
| M1 meta quarter-Kelly, no shift damping | 17.1% | 1.06 | -23.6% | 0.73 | 1.13 | 1.02 |
| **M2 meta quarter-Kelly + shift damping** (= `v5_meta_kelly_shift`) | 16.7% | **1.15** | **-18.2%** | **0.92** | 1.50 | 0.88 |
| M3 = M2 + drawdown breaker | identical to M2 (breaker never triggered) | | | | | |
| M4 meta half-Kelly + shift damping | 16.5% | 1.12 | -20.8% | 0.79 | 1.49 | 0.85 |

* **Shift damping works when it scales capital smoothly** (M2 vs M1: Sharpe +0.09, drawdown -24% -> -18%).
  This contrasts with the discrete regime switches in `reports/DIAGNOSTICS.md`, which cost return.
* **Sharpe goal: met, but modestly.** 1.15 vs 1.12 is within backtest noise (~0.1). The more reliable gain is the
  **drawdown cut from -28% to -18%**. The improvement came from 2016-20; in 2021-26 M2 was worse.
* The price is return (16.7% vs 24.2%): quarter-Kelly with per-sleeve caps leaves ~45% of capital in T-bills.
  Half-Kelly did not change that because the caps bind.
* **S2 is a genuine diversifier** (correlation 0.39 with v3, -8% max drawdown). **S3 and the v5 features did not
  add value** at daily frequency (IC ~0.01, turnover 106x/yr for S3).

## Part 2: deep learning for shifting time series, plus leverage

Model (`qts/model/deep.py`, JAX/Flax, CPU): RevIN-style instance normalisation, temporal Transformer over 20
days of 39 features, market-guided FiLM gating on 14 market/regime signals (MASTER, AAAI 2024), inter-stock
attention across the day's cross-section, 10-decile head. Shift handling: purged time-ordered early stopping,
quarterly incremental fine-tuning with replay of older data plus a full refit every 4th retrain
(DoubleAdapt-style). The ensemble variant blends with LightGBM by recent realised IC (OneNet-style online
weighting).

| | CAGR | Sharpe | Max DD | Calmar | CAGR 16-20 / 21-26 | Sharpe 16-20 / 21-26 |
|---|---|---|---|---|---|---|
| v3_alpha_trend (LightGBM) | 24.2% | 1.12 | -27.8% | 0.87 | 28.7 / 20.7% | 1.25 / 1.02 |
| `v5_deep_ens_100` (deep + LGBM ensemble) | 28.3% | 1.21 | -29.4% | 0.96 | 28.2 / 28.7% | 1.27 / 1.18 |
| **`v5_deep_100` (deep only)** | **30.1%** | **1.27** | **-23.8%** | **1.27** | 26.1 / 34.0% | 1.32 / 1.28 |
| v4_risk1_130 (LightGBM, 130%) | 29.1% | 1.10 | -34.4% | 0.85 | 35.5 / 24.3% | 1.32 / 0.94 |
| `v5_deep_ens_130` (130%) | 33.4% | 1.21 | -41.3% | 0.81 | 37.8 / 30.0% | 1.46 / 1.05 |
| v4_risk2_220 (LightGBM, 220%) | 30.6% | 0.93 | -49.2% | 0.62 | 40.8 / 23.0% | 1.22 / 0.73 |
| **`v5_deep_ens_220` (220%, highest return)** | **36.1%** | 1.06 | **-50.4%** | 0.72 | 41.7 / 32.1% | 1.27 / 0.93 |
| QQQ | 18.8% | 0.81 | -35.1% | 0.54 | 24.5 / 14.4% | 1.01 / 0.64 |

Calendar years (%):

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v5_deep_100 | 16.1 | 28.8 | 5.8 | 20.5 | 66.9 | 29.3 | -15.7 | 61.1 | 87.2 | 38.6 | 18.8 |
| v5_deep_ens_130 | 32.3 | 47.9 | 12.9 | 34.2 | 67.4 | 32.0 | -36.9 | 51.4 | 67.7 | 74.3 | 23.1 |
| v5_deep_ens_220 | 31.3 | 81.2 | 1.0 | 40.4 | 68.9 | 51.5 | -46.9 | 57.7 | 67.3 | 81.7 | 28.0 |
| QQQ | 9.4 | 32.7 | -0.1 | 39.0 | 48.4 | 27.4 | -32.6 | 54.9 | 25.6 | 20.8 | 7.2 |

* **The deep model improved every structure it was put into**, and most in 2021-26, where LightGBM's edge had
  faded (Sharpe 1.28 vs 1.02 fully invested). A single train/test check (train to 2018, test 2019-20) gave rank
  IC 0.125 vs LightGBM's 0.061.
* **Deep-only beat the online ensemble.** The ensemble weight is clipped to [0.2, 0.8], so it never fully trusted
  the better model. Both are kept as separate strategies; the ensemble hedges against the deep model failing live.
* **Leverage:** 130% raises return about 3 points/yr with a similar Sharpe. 220% adds another ~3 points at the cost
  of a **-50% drawdown** (2022: -47%). Sharpe falls because of 3x products' volatility decay.

## Caveats (important)

1. **Same universe hindsight as before** (`reports/DIAGNOSTICS.md` section 4). The deep model was not re-tested on
   the pre-2015 universe (each deep walk-forward takes ~35 min on CPU).
2. **One random seed.** Neural results vary by seed; a multi-seed ensemble would be more robust and is the obvious
   next step.
3. Model choices (window 20, width 48, 4 epochs) were set once before the walk-forward. The only change after a
   look at data was reducing epochs from 8 to 4, because validation loss was best after epoch 1. No tuning on the
   backtest results.
4. Deep strategies need `jax` (in `requirements.txt`; GitHub Actions installs it). They are **not** in the desktop
   executable, which stays small.

## Paper accounts started 2026-11-06

`v5_meta_kelly_shift`, `v5_deep_ens_100`, `v5_deep_100`, `v5_deep_ens_130`, `v5_deep_ens_220`, alongside v1-v4
(14 accounts, `paper/LEADERBOARD.md`). The meta-allocator uses a fixed warm-up split for its first 126 days, until
it has enough sleeve history for Kelly sizing.
