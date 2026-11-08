# Backtest report

_Walk-forward, purged + embargoed, retrained every 63 trading days; weekly rebalancing;
decisions at close, fills at next open; spread + square-root impact costs; dividends reinvested._

![equity](backtest_equity.png)

## Performance (net of costs)

| | Total Return | Cagr | Vol | Sharpe | Sortino | Max Drawdown | Calmar |
|---|---|---|---|---|---|---|---|
| **Strategy** | 342.4% | 14.7% | 14.6% | 0.89 | 1.16 | -28.8% | 0.51 |
| SPY | 334.9% | 14.6% | 17.7% | 0.75 | 0.91 | -33.7% | 0.43 |
| QQQ | 546.4% | 18.8% | 22.3% | 0.81 | 1.02 | -35.1% | 0.54 |
| 60/40 | 160.3% | 9.2% | 10.5% | 0.74 | 0.91 | -21.3% | 0.43 |
| EW universe | 947.7% | 24.2% | 20.0% | 1.10 | 1.36 | -32.5% | 0.75 |

* Annual turnover: **17.8x** NAV, cost drag: **0.36% / yr**
* Time in regimes: bull 75%, transition 20%, shock 5%
* ACI 80%-interval realised coverage: 79.9%

## Signal quality (out of sample)

* Mean rank IC: **0.0430** (t-stat with overlap correction: 2.37)
* IC by year: 2016: +0.083, 2017: +0.068, 2018: -0.005, 2019: +0.059, 2020: +0.115, 2021: -0.008, 2022: -0.059, 2023: +0.025, 2024: +0.059, 2025: +0.104, 2026: +0.030

![deciles](backtest_deciles.png)

## Stage-gate checks

| Gate | Result |
|---|---|
| Sharpe > SPY, QQQ, 60/40 | PASS |
| Calmar > SPY, QQQ, 60/40 | FAIL |
| Max drawdown shallower than SPY and QQQ | PASS |
| CAGR > equal-weight universe (skill beyond universe choice) | FAIL |
| Mean OOS IC > 0 with t > 2 | PASS |
| Top decile > bottom decile | PASS |

## Caveats (read before trusting the numbers)

1. **Hindsight universe.** The ticker list was chosen in 2026; it includes stocks that became famous
   winners. This inflates *both* the strategy and the "EW universe" benchmark. The comparison that
   measures model skill is **Strategy vs EW universe**, not Strategy vs SPY.
2. Hyper-parameters were fixed a priori, but the designer (and the model family) was chosen knowing
   2016-2026 market history; expect live results to be worse than the backtest.
3. Costs assume a zero-commission broker and liquid large caps at small size.
4. **Post-hoc changes (data snooping disclosure).** Three changes were made after looking at
   backtest output: (a) turnover aversion in the optimizer, (b) averaging the last 4 weekly forecasts
   (turnover fell from ~35x to ~18x per year), (c) a regime-dependent portfolio beta cap after the first
   full run showed high-beta concentration in 2022 (Sharpe 0.80 -> 0.90, max DD -31.9% -> -28.8%).
   Part of that improvement is in-sample.
5. The only unbiased test is the **forward paper-trading ledger** in `paper/`.
