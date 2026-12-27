# Hindsight in the NFCI: how much of the macro TQQQ backtests is it?

**Answer: about 0.5 to 3 points of yearly return, at least. In the main engine two thirds or more of it comes from
the first quarter of 2020, where one revised week called the Covid crash.**
Without it, the macro overlays show no gain over plain trend + volatility sizing since 2016. Live and paper decisions
are not affected: they use the value published that week. The backtests are what is too good.

Reproduce: `python -m qts.macro_letf.nfci_check` (research backtest); `nfci_check.engine_navs()` (main engine).
Data to 2026-12-24 (engine: 2026-12-18). Files: `nfci_check.csv`, `nfci_check_engine.csv`, `nfci_vintages.csv`.

## The problem

The Chicago Fed re-estimates the whole history of its financial conditions index (NFCI) every week. The strategies use
the sign of its 13-week change as one of four growth votes, and the backtests read today's file for all past days.

Six older files (FRED copies in the Internet Archive, 2017 to 2023) show the size of the changes. Compared with
today's file, the sign of the 13-week change differs in 4-9% of the weeks since 2006. The week that matters most:

| 13-week change, week ending 2020-02-14 | value | vote |
|---|---|---|
| file of March 2021 | -0.015 | conditions easing |
| file of November 2023 | +0.004 | tightening |
| today's file | +0.043 | tightening |

With today's file the model says "stagflation, half size" on 2020-02-19, the day the market peaked before the Covid
crash. With the 2021 file it does not. The original release of February 2020 was not found.

## Main engine (real ETF prices, costs included)

| NFCI vote | `macro_trend_tqqq` 2011-26 | 2016-26 | `_aggr` 2011-26 | 2016-26 |
|---|---|---|---|---|
| today's file (as published) | 29.6% / 0.84 | 30.4% / 0.84 | 27.3% / 0.75 | 28.1% / 0.74 |
| **older files** | **28.0% / 0.80** | **28.0% / 0.79** | **25.2% / 0.71** | **25.1% / 0.69** |
| 1 week later | 26.6% / 0.78 | 27.2% / 0.78 | 24.1% / 0.69 | 24.7% / 0.68 |
| 4 weeks later | 25.3% / 0.75 | 26.8% / 0.77 | 22.5% / 0.65 | 24.1% / 0.67 |
| no NFCI, 2 of 3 votes | 26.3% / 0.79 | 27.7% / 0.80 | 25.9% / 0.73 | 28.4% / 0.76 |
| no NFCI, 1 of 3 votes | 25.2% / 0.74 | 29.2% / 0.81 | 22.6% / 0.65 | 26.7% / 0.71 |
| 13-week change of the VIX instead | 28.8% / 0.83 | 32.7% / 0.89 | 28.0% / 0.76 | 32.2% / 0.82 |
| macro overlays off | 24.4% / 0.72 | 28.7% / 0.80 | 22.2% / 0.64 | 26.2% / 0.70 |

CAGR / Sharpe. In the research backtest (2006-26, average of the five possible weekly decision days) older files cost
0.5-0.6 points: 23.9% to 23.3%, and 25.5% to 24.9% for `_aggr`.

## Reading it

* **Older files are the closest thing to the truth here, and still too kind.** Each day uses the first file published
  after it, which already contains some later information, and days after November 2023 still use today's file. The
  loss of 1.6-2.4 points (`_aggr` 2.1-3.0) in the engine is therefore a minimum. Leaving out the first quarter of
  2020 it is about 0.5 points.
* **Delays are not a clean measure of hindsight**: they also make an honest signal stale. They do show that results
  depend on the exact week, which is a weakness in itself.
* **The overlays' advantage is not proven.** Since 2011 they add 5 points a year with today's file and 3.6 with
  older files, mostly in 2011 and 2015; since 2016 they add 1.7 and -0.7. Even with today's file, no 95%
  interval for "overlays versus none" excludes zero.
* All Sharpe gaps to today's file are below 0.1 except for the 8-week delay (up to 0.16), "1 of 3 votes" (0.10) and
  "macro off" (0.12) since 2011. This repository treats less than 0.1 as noise.
* The VIX version needs no revised data and does as well, but it was tried after seeing the problem and its lead is
  within noise. It is a candidate for a forward test, not a replacement.

## Forward test: `macro_trend_tqqq_vix`

Registered on 2026-12-27, in the daily paper run from the next session. Only the NFCI vote changes: the VIX's change over
91 calendar days, negative = growth vote. Rules fixed before the first day:

* Compare with `macro_trend_tqqq` from the new account's start date, not from that account's own start (2026-12-16).
* **It will not show which one earns more.** In the backtest the two differ by 5.5% a year (standard deviation) for an
  average gap of about half a point, so a clear verdict on return would take centuries. Going by return is not a reason to switch.
* What it can show within a year: whether the account follows a backtest rerun later over the same days. The VIX is
  never revised, so it should; for the NFCI account the same rerun measures the hindsight directly.
* The two quadrants differed on 9% of days, so long stretches with identical positions are normal.

## Also found

The tables in `MACRO_LETF.md` and `AGGRESSIVE_LETF.md` compute the macro features on trading days, so "63 days" is
three months but the CPI "yearly" change spans 365 trading days (17 months) and the NFCI change 18 weeks. The live
strategy and the main engine use calendar days, as intended. The two agree on the quadrant on 72% of days. The effect
on results is small and in the live version's favour: 21.9% a year with the report's version, 23.9% with the live one
(both with today's NFCI file, average of five weekly decision days).

## Not checked

* The mixes `v8_mix_*_tqqq` hold 50% in `macro_trend_tqqq`, so roughly half the effect should carry over (not run).
* Other revised series: CPI seasonal factors, claims, and in the global macro study the OECD leading indicator, CFNAI
  and the St. Louis Fed stress index. See the note in `../gmacro/GMACRO.md`.
