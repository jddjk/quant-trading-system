# v6 (market-adaptive) and v7 (fee-aware): results

Walk-forward backtests 2016-01-04 to 2026-11-06, same data, model (deep), execution and spread/impact costs as
every other report. Reproduce: `python -m qts.analysis.evaluate --set v6` and
`python -m qts.analysis.evaluate --set v7 --commission 0.0025`.

## 1. v6 without broker commission (reports/v6_eval)

| | CAGR | Sharpe | Max DD | Turnover/yr |
|---|---|---|---|---|
| v5_deep_100 (reference) | 29.9% | 1.26 | -24.2% | 25.9x |
| A0 sector-flow tilt only | 29.5% | 1.21 | -42.5% | 30.6x |
| A1 market states only | 31.0% | **1.31** | -29.4% | 24.1x |
| `v6_adaptive_100` (states + flow) | 31.2% | 1.27 | -37.1% | 30.5x |
| `v6_adaptive_lev150` | 32.8% | 1.19 | -39.8% | 26.4x |

* **Market states (bull / sideways / bear) helped a little**: higher Sharpe, mostly in 2016-20.
* **The sector money-flow tilt hurt**: more trading and much deeper drawdowns (2022: -32% vs -16%). Money flowing
  into a sector chased late-stage moves that then reversed. It is shown in the rankings for information only.

## 2. With Toss's 0.25% commission on every trade (reports/v7_eval)

| | CAGR | Sharpe | Max DD | Turnover/yr | CAGR 2016-20 / 2021-26 |
|---|---|---|---|---|---|
| v5_deep_100 (fee-blind) | 21.6% | 0.95 | -30.5% | 25.9x | 18.1 / 25.2% |
| v6_adaptive_100 (fee-blind) | 21.7% | 0.93 | -43.3% | 30.3x | 19.6 / 23.8% |
| `v7_deep_fee` | 23.8% | 1.05 | -29.4% | 11.6x | 19.3 / 28.0% |
| **`v7_adaptive_fee`** | **24.9%** | **1.10** | **-28.8%** | 11.6x | 19.9 / 29.6% |
| `v7_adaptive_fee_lev150` | 27.3% | 1.05 | -30.2% | 11.6x | 26.3 / 28.7% |
| QQQ (buy & hold) | 19.2% | 0.82 | -35.1% | | 24.5 / 15.1% |
| Equal-weight universe (buy & hold) | 24.6% | 1.11 | -32.5% | | 26.8 / 23.1% |

Calendar years (%), after commission:

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v5_deep_100 | 10.0 | 19.0 | -6.3 | 19.3 | 56.7 | 22.7 | -21.3 | 52.2 | 74.4 | 32.7 | 7.0 |
| v7_deep_fee | 13.3 | 29.8 | -10.9 | 18.9 | 54.9 | 26.5 | -19.0 | 33.8 | 92.8 | 32.7 | 19.4 |
| v7_adaptive_fee | 16.8 | 32.7 | -6.0 | 29.3 | 31.3 | 16.8 | -11.8 | 70.0 | 118.7 | 15.9 | 0.6 |
| v7_adaptive_fee_lev150 | 14.9 | 50.8 | -1.5 | 39.0 | 35.1 | 29.5 | -18.7 | 74.3 | 99.8 | 13.3 | 2.7 |
| QQQ | 9.4 | 32.7 | -0.1 | 39.0 | 48.4 | 27.4 | -32.6 | 54.9 | 25.6 | 20.8 | 11.0 |

* **Commission is the largest single cost.** At 0.25% per trade it takes ~8 points a year from `v5_deep_100`
  (29.9% -> 21.6%).
* **Putting the commission into the optimizer** (`v7_*`) cuts trading from ~26x to ~12x a year and recovers
  2-3 points a year, with equal or smaller drawdowns.
* **Best risk-adjusted after fees: `v7_adaptive_fee`** (24.9%, Sharpe 1.10, -28.8%). `v7_adaptive_fee_lev150` earns
  more (27.3%) with a lower Sharpe and needs the leveraged-ETF prerequisites.

## Caveats (read before trusting the numbers)

* **The model barely beats simply holding its own stock list equally weighted** (24.6%, Sharpe 1.11) once fees are
  paid. Much of every high CAGR here comes from the stock list itself, which was chosen with hindsight
  (`reports/DIAGNOSTICS.md` section 4). The forward paper record is the real test.
* `v7_adaptive` drops the flow tilt **because** of the v6 test above: a mild after-the-fact choice. The fee-aware
  optimizer was decided before testing.
* 2026 so far is weak for the adaptive versions (+0.6%): the market-state rules held back during this year's rally.
* News is not in these backtests (no historical archive).

## Recommendation

For the real account: **`v7_adaptive_fee`** (no leverage; allowed under the basic Korean policy). Switch in the
dashboard (My real account -> Controls -> Arm / switch strategy). Its paper account starts at the next daily update,
so compare it with `v5_deep_100` live over the coming months.
