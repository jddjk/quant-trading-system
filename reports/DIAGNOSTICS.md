# Diagnostics: where the return went, and what replaced it (v3)

All numbers: walk-forward backtest 2016-01-04 to 2026-11-06, weekly rebalancing, next-open fills,
spread + square-root impact costs, dividends reinvested. Raw outputs are in `reports/diagnostics/`,
`reports/v3_eval/` and `reports/v3_final/`. Reproduce with
`python -m qts.analysis.run_diagnostics` and `python -m qts.analysis.evaluate --set v3|final`.

## 1. What ate the return? (attribution vs QQQ)

Each day's return is split into **stock selection** (the picks vs QQQ at the invested weight),
**exposure** (being under- or over-invested vs 100% QQQ), the **bond sleeve**, **costs**, and a small residual.

![waterfall](diagnostics/waterfall.png)

| % per year | QQQ | selection | **exposure** | bonds | costs | other | = strategy |
|---|---|---|---|---|---|---|---|
| v1 | 19.7 | **+5.4** | **-8.0** | +0.1 | -0.4 | -0.8 | 16.1 |
| v2 | 19.7 | +0.4 | **-8.1** | +0.1 | -0.3 | -0.5 | 11.3 |

* **The regime engine's de-risking ("exposure") is the single biggest drain: about 8%/yr**, in both v1 and v2.
* Most of it happened on the 141 *shock* days (5% of the period). QQQ returned about +96% annualised on those
  days because shocks were detected near bottoms, so being out cost about -74% annualised while it lasted.
  The 536 *transition* days cost another -18% annualised.
* v2's IPCA residual target removed market beta as intended, but with it most of the stock-selection
  edge (+0.4%/yr vs v1's +5.4%/yr).
* The bond sleeve was roughly neutral overall but **lost 4% in 2022**: the rate-shock rule switched to
  short-duration bonds too late.
* Trading costs (~0.3-0.4%/yr) are not the problem.

## 2. What if we had not done it? (component ablations)

| Variant (2016-2026) | CAGR | Sharpe | Max DD |
|---|---|---|---|
| v2 as designed | 11.3% | 0.89 | -21.0% |
| v2 without regime overlay | **18.9%** | **1.05** | -27.8% |
| v2 without WDRO | 10.4% | 0.80 | -22.7% |
| v2 without beta cap | 11.2% | 0.89 | -21.0% |
| v2 with risk penalties x0.25 | 17.2% | 1.05 | -31.5% |
| v2 without forecast smoothing | 11.2% | 0.86 | -20.4% |
| v2 with raw target (no IPCA) | 16.4% | 0.99 | -26.3% |
| v2 with Ledoit-Wolf instead of Gerber/RMT | 11.2% | 0.90 | -20.9% |
| v2 with ACI instead of Conformal PID | 11.1% | 0.89 | -21.3% |
| v1 as designed | 16.2% | 0.98 | -26.7% |
| v1 without regime overlay | **25.6%** | **1.10** | -32.2% |
| QQQ | 18.8% | 0.81 | -35.1% |

Removing the regime overlay raised CAGR by 7-9 points **and** Sharpe, at the cost of 5-7 points of
extra max drawdown. Gerber/RMT, the calibrators, smoothing and the beta cap made little difference either way.

## 3. Did the distribution-shift machinery work? (v2, plan v4)

**Detection: yes. Usefulness: no**, except WDRO.

![spells](diagnostics/spells_v2.png)

* Every major stress (Feb 2018, COVID, 2022, Aug 2024, Apr 2025) was flagged.
* But of 57 defensive spells, **only 11 helped**. Summed over spells (spell + 20 days), de-risking cost
  **-130 percentage points** vs staying invested; the 13 shock spells cost -4.5 pp each on average.
  Signals built from VIX and drawdowns fire *after* the drop and stay on into the rebound.
* The Mahalanobis shift signal was **slow**: 131 trading days after the 2021-11 peak; 3-5 days in the
  fast crashes (already after most of the fall). BOCPD was faster but noisy.
* **WDRO was the only shift-driven component that helped** (+0.9%/yr CAGR, Sharpe 0.80 -> 0.89): it
  smoothly de-concentrated the book instead of cutting exposure.

v2's largest losses:

| Peak to trough | Depth | QQQ | Main cause |
|---|---|---|---|
| 2021-11 -> 2023-03 | -21.0% | -25.8% | speculative names (ASTS, RGTI, RKLB) + bond sleeve -2.9% |
| 2018-01 -> 2018-05 | -13.5% | -5.2% | shock filter sold after the Feb-2018 drop: exposure -4.8% |
| 2021-01 -> 2021-03 | -11.5% | -7.3% | selection (ASTS, TSLA, CRWD) |
| 2020-02 -> 2020-05 | -8.6% | -3.1% | defensive early (good), then missed the rebound |

## 4. The hindsight problem (read this before trusting any CAGR above 20%)

The universe was chosen in 2026 and contains recent winners (IONQ, RGTI, ASTS, PLTR...).

| | 2016-2026 | 2016-2020 | 2021-2026 |
|---|---|---|---|
| ML selection, fully invested, all 100 names | 27.1% | 34.1% | 21.7% |
| Equal-weight all 100 names (no model) | 24.2% | 26.8% | 22.4% |
| ML selection, only the 88 names listed before 2015 | 22.3% | 28.6% | 17.4% |
| Equal-weight those 88 names | 21.9% | 25.4% | 19.1% |
| QQQ | 18.8% | 24.5% | 14.4% |

* Most of the "beats QQQ" gap comes from the **universe**, not the model.
* The model's stock-picking edge is **real but small and unstable**: strong in 2016-2020, roughly zero
  after 2021.
* 2025's +49% came largely from hindsight theme names; without them, 2025 was +11%.

**Realistic expectation:** hindsight-free backtests are the better guide, and live results usually come in
below even those.

## 5. What was tried for v3 (all reported, none hidden)

| Candidate | CAGR | Sharpe | Max DD |
|---|---|---|---|
| A fully invested 1.0x | 27.1% | 1.09 | -32.3% |
| B vol-target 22% (<=1.0x) | 20.6% | 1.02 | -31.0% |
| C vol-target 22% (<=1.5x) | 22.8% | 1.00 | -34.5% |
| D = C + fast crash filter | 22.2% | 1.00 | -35.6% |
| E = C + slow trend filter | 22.7% | 1.06 | -31.2% |
| F constant 1.3x | 33.1% | 1.09 | -37.8% |
| **I fully invested + slow trend filter** | **24.2%** | **1.12** | **-27.8%** |
| **J = I at 1.3x** | **29.7%** | **1.11** | **-34.4%** |
| K = I on pre-2015 universe (hindsight-free) | 20.3% | 1.05 | -27.2% |
| L = J on pre-2015 universe (hindsight-free) | 23.1% | 0.99 | -30.3% |

* **Volatility targeting and the fast crash filter lost return** in this decade (V-shaped recoveries);
  they are not used.
* **The slow trend filter** (halve exposure into T-bills only while *both* SPY and QQQ are below their
  200-day averages) cost about 3%/yr vs fully invested, but cut max drawdown from -32% to -28% and
  2022 from -26% to -22%. It is kept as **insurance against a multi-year bear market** (2000-02, 2008), which
  this sample does not contain. Without it, a fully invested growth book could lose 50-80% in such a period.

![v3](diagnostics/v3_vs_benchmarks.png)

## 6. Adopted: two new strategies (paper trading from 2026-11-06)

| Strategy | What | Backtest (hindsight-free) | Backtest (full universe) |
|---|---|---|---|
| `v3_alpha_trend` | v1 ML selection, 100% invested, slow trend insurance, no bonds | 20.3%/yr, DD -27% | 24.2%/yr, DD -28% |
| `v3_alpha_trend_lev130` | same at 1.3x on margin (T-bill + 1.5%) | 23.1%/yr, DD -30% | 29.7%/yr, DD -34% |

v1 and v2 keep running unchanged for comparison.

## 7. Honest view of the 20-30% goal

* Beating QQQ by a few points with a QQQ-like or better drawdown is **plausible**. Both v3 strategies did
  so in both halves of the sample, even on the hindsight-free universe.
* 20-25% per year **sustained** is roughly what a fully invested, concentrated growth book did in an
  exceptional decade for US tech. Expect years like 2022 (-22% to -28%) along the way.
* **30% realistically requires leverage**, and leverage turns a -35% QQQ-type drawdown into -45% or worse.
  In a 2008-type crash, 1.3x could lose more than half the account, even with the trend filter, because the
  filter reacts with a lag.
* The live paper accounts are the arbiter. Judge after at least 6-12 months, against QQQ **and** against
  `base_momentum_12_1`.

## 8. Next improvements with real expected value

1. **Larger, rules-based universe** (all S&P 500 + Nasdaq-100 members). This raises breadth (more independent
   bets for the model) and replaces hand-picked theme names. Point-in-time membership data would remove the
   remaining survivorship bias.
2. **Point-in-time fundamentals** (quality, profitability, earnings revisions) as model features. Value
   and quality signals are the most robust documented equity factors that the current price-only model lacks.
3. **Model ensemble** (LightGBM + linear ranker + momentum) to stabilise the edge across periods.
4. **Fix the bond sleeve's rate-shock rule** if bonds are ever reintroduced (use the bond trend itself).
