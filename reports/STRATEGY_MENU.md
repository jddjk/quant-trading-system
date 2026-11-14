# Strategy menu: every strategy after Toss fees, plus day-trading and calendar ideas tested

All numbers: walk-forward backtests 2016-01-04 to 2026-11-06, **after Toss's 0.25% commission on every trade**
(plus spreads and market impact), same data and execution. Reproduce: `python -m qts.analysis.evaluate --set v8
--commission 0.0025` (new strategies), `reports/all_strategies_after_fees.csv` (all).

## 1. Ranking (highest return first)

| Strategy | What it holds | Return/yr | Sharpe | Worst fall | Worst year |
|---|---|---|---|---|---|
| TQQQ buy & hold (reference) | 3x Nasdaq-100 | 34.5% | 0.76 | -82% | -79% |
| **`v8_deep_ens_220_fee`** | 40% model-picked stocks + 60% 3x theme/index ETFs (TQQQ, SOXL, UPRO...), fee-aware | **33.5%** | 1.00 | -49% | -46% |
| `v5_deep_ens_220` | same, fee-blind | 29.9% | 0.92 | -55% | -50% |
| **`v8_mix_lev150_tqqq`** | 50% `v7_adaptive_fee_lev150` + 50% `macro_trend_tqqq` | 29.3% | 0.97 | -41% | -32% |
| **`v8_mix_stocks_tqqq`** | 50% `v7_adaptive_fee` + 50% `macro_trend_tqqq` | 28.4% | 1.01 | -38% | -29% |
| `macro_trend_tqqq` | TQQQ by trend + volatility sizing, macro overlays | 28.4% | 0.80 | -52% | -45% |
| `v5_deep_ens_130` | 70% stocks + 30% 2x theme ETFs | 27.3% | 1.03 | -45% | -40% |
| `v7_adaptive_fee_lev150` | stocks by market state + TQQQ in bull markets | 26.8% | 1.04 | -30% | -19% |
| **`v7_adaptive_fee`** | stocks by market state, no leverage | 24.6% | **1.10** | **-29%** | **-12%** |
| `v7_deep_fee` | stocks, fully invested, fee-aware | 23.6% | 1.05 | -29% | -19% |
| `v5_deep_100` | stocks, fee-blind | 21.4% | 0.94 | -31% | -21% |
| QQQ buy & hold | Nasdaq-100 | 18.8% | 0.81 | -35% | -33% |
| SPY buy & hold | S&P 500 | 14.6% | 0.76 | -34% | -18% |
| `v5_meta_kelly_shift` | four sleeves, high turnover | 4.6% | 0.29 | -29% | -20% |

What made the difference:
* **Putting the fee into every decision** (`v7`, `v8`): trades 12x instead of 19-26x a year, +2-4 points/yr.
* **Combining stocks with leveraged-index trend** (`v8_mix_*`): the two lose money at different times, so the
  mix keeps most of the return with a much smaller worst fall (-38% vs -49% to -52%).
* **The highest return comes with the deepest falls**: `v8_deep_ens_220_fee` lost 46% in 2022.

## 2. The 5-minute opening-range breakout (ORB)

Published: Zarattini & Aziz (2023) report a 5-minute ORB on QQQ / TQQQ with large returns (e.g. a reported
33% a year on QQQ 2016-2023), assuming about $0.0005 per share commission and, for QQQ, up to 4x margin.
Rules tested here: the first 5-minute candle's direction; entry at the next candle; stop at the other end of the
first candle; target 2R (or 10R) or exit at the close. Last 60 days of 5-minute data
(`python -m qts.intraday.orb`; on your PC `--source alpaca --start 2016-01-01` for 10 years):

| | Win rate | Cost per trade in R | Win rate needed | Result |
|---|---|---|---|---|
| QQQ 2R, Toss costs | 40% | 2.1 R | > 100% | -24% |
| TQQQ 2R, Toss costs | 37% | 0.72 R | 61% | -23% |
| QQQ 2R, paper's costs | 40% | ~0 | 35% | +3.5% |
| TQQQ 10R, paper's costs | 30% | ~0 | 27% | +8.6% |

**With Toss's 0.25% commission it cannot work**: the first 5-minute candle is only ~0.2% tall on QQQ (~0.7% on
TQQQ), so a 0.5% round trip costs more than the amount risked. It needs a per-share-commission broker. Also,
Korean investors cannot short US stocks at Toss, which removes half the trades. An independent replication on
index CFDs reported the gross edge but zero net of costs.

## 3. Other techniques tested with Toss costs

| Idea | Result after costs | Verdict |
|---|---|---|
| Turn of the month (hold TQQQ last day + first 3 days) | +3.2%/yr (QQQ: -1.4%) | no |
| Intraday volatility sizing / stops / crash cuts on TQQQ | all lower than daily-only, even at zero cost | no (reports/INTRADAY.md) |
| Rotating among 12 leveraged ETFs (ML or rules) | ~0-12%/yr | no (reports/MACRO_LETF.md) |
| Sector money-flow tilt | deeper drawdowns | no (reports/V6_ADAPTIVE.md) |

What does work, in this system and in the research literature:
1. **Trend following** (200-day filter) on leveraged index ETFs: avoids the worst of bear markets.
2. **Volatility sizing**: smaller positions when markets are turbulent (decay of leveraged ETFs grows with
   volatility squared).
3. **Momentum-style stock selection** (the deep model's ranking).
4. **Diversifying across strategies that fail at different times** (the `v8_mix_*` result).
5. **Trading less**: fee-aware decisions; no day trading at 0.25% commissions.
6. Tax awareness (Korea: 22% on overseas gains above 2.5 million won a year): fewer, larger realised gains.

## 4. Caveats

* The stock list was chosen with hindsight; holding it equal-weighted returned 24.5%/yr. Part of every
  stock-based number above is the list, not the model.
* Many variants were tried; the best of many backtests is optimistic. The paper accounts are the real test.
* Leveraged ETFs can fall 50%+ in months. Size the account so a -50% year is survivable.
