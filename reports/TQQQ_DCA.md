# Accumulating TQQQ month by month: rules and precautions

$1,000 invested on the first trading day of every month; every trade costs 0.3%. TQQQ / QLD before 2010 / 2006 are
rebuilt from QQQ with the exact daily reset, financing and fees (reports/MACRO_LETF.md). Reproduce:
`python -m qts.analysis.tqqq_dca` (all numbers in `reports/tqqq_dca/cohorts.csv`).

## 1. Ten years of monthly buying, by start year

Money-weighted return per year:

| Rule | 2000-01 | 2003-01 | 2007-01 | 2009-03 | 2012-01 | 2015-01 |
|---|---|---|---|---|---|---|
| QQQ 1x, buy & hold | +3% | +9% | +15% | +17% | +24% | +19% |
| QLD 2x, buy & hold | -1% | +12% | +26% | +33% | +43% | +31% |
| TQQQ 3x, buy & hold | -8% | +9% | +33% | +44% | +57% | +35% |
| TQQQ, only above the 200-day average | +4% | -2% | +16% | +20% | +40% | +36% |
| TQQQ, 200-day + volatility sizing | +2% | +1% | +15% | +21% | +34% | +33% |
| 50% TQQQ / 50% T-bills, quarterly rebalance | +0% | +9% | +19% | +24% | +32% | +25% |
| TQQQ, half kept in reserve for 20%+ dips | -6% | +9% | +24% | +26% | +44% | +34% |

Worst fall of the account:

| Rule | 2000-01 | 2003-01 | 2007-01 | 2009-03 | 2012-01 | 2015-01 |
|---|---|---|---|---|---|---|
| QQQ 1x, buy & hold | -48% | -46% | -37% | -22% | -28% | -31% |
| QLD 2x, buy & hold | -79% | -78% | -68% | -42% | -52% | -62% |
| TQQQ 3x, buy & hold | -93% | -92% | -85% | -58% | -70% | -81% |
| TQQQ, only above the 200-day average | -64% | -57% | -54% | -52% | -56% | -55% |
| TQQQ, 200-day + volatility sizing | -42% | -40% | -44% | -42% | -42% | -37% |
| 50% TQQQ / 50% T-bills, quarterly rebalance | -64% | -60% | -43% | -28% | -39% | -48% |
| TQQQ, half kept in reserve for 20%+ dips | -90% | -89% | -85% | -47% | -68% | -80% |

Worst point compared with the money put in:

| Rule | 2000-01 | 2003-01 | 2007-01 | 2009-03 | 2012-01 | 2015-01 |
|---|---|---|---|---|---|---|
| QQQ 1x, buy & hold | -56% | -33% | -44% | -4% | -4% | -10% |
| QLD 2x, buy & hold | -81% | -67% | -73% | -7% | -8% | -21% |
| TQQQ 3x, buy & hold | -91% | -87% | -88% | -11% | -13% | -33% |
| TQQQ, only above the 200-day average | -67% | -41% | -37% | -27% | -12% | -31% |
| TQQQ, 200-day + volatility sizing | -38% | -33% | -28% | -12% | -13% | -30% |
| 50% TQQQ / 50% T-bills, quarterly rebalance | -62% | -52% | -52% | -5% | -4% | -14% |
| TQQQ, half kept in reserve for 20%+ dips | -91% | -83% | -85% | -11% | -6% | -13% |

## 2. From each start year until November 2026

Money-weighted return per year:

| Rule | 2000-01 | 2003-01 | 2007-01 | 2009-03 | 2012-01 | 2015-01 | 2018-01 | 2021-01 |
|---|---|---|---|---|---|---|---|---|
| QQQ 1x, buy & hold | +15% | +17% | +18% | +19% | +19% | +19% | +19% | +18% |
| QLD 2x, buy & hold | +23% | +26% | +30% | +32% | +31% | +30% | +28% | +26% |
| TQQQ 3x, buy & hold | +25% | +29% | +35% | +38% | +35% | +33% | +30% | +29% |
| TQQQ, only above the 200-day average | +19% | +22% | +25% | +27% | +29% | +28% | +28% | +23% |
| TQQQ, 200-day + volatility sizing | +19% | +21% | +24% | +26% | +27% | +26% | +26% | +23% |
| 50% TQQQ / 50% T-bills, quarterly rebalance | +18% | +20% | +23% | +24% | +23% | +23% | +22% | +20% |
| TQQQ, half kept in reserve for 20%+ dips | +24% | +27% | +31% | +29% | +29% | +32% | +34% | +34% |

Worst fall of the account:

| Rule | 2000-01 | 2003-01 | 2007-01 | 2009-03 | 2012-01 | 2015-01 | 2018-01 | 2021-01 |
|---|---|---|---|---|---|---|---|---|
| QQQ 1x, buy & hold | -48% | -46% | -37% | -34% | -33% | -31% | -28% | -21% |
| QLD 2x, buy & hold | -79% | -78% | -68% | -63% | -63% | -62% | -58% | -40% |
| TQQQ 3x, buy & hold | -93% | -92% | -85% | -82% | -81% | -81% | -79% | -62% |
| TQQQ, only above the 200-day average | -64% | -58% | -57% | -57% | -56% | -55% | -54% | -43% |
| TQQQ, 200-day + volatility sizing | -45% | -45% | -44% | -44% | -42% | -37% | -35% | -35% |
| 50% TQQQ / 50% T-bills, quarterly rebalance | -64% | -60% | -50% | -50% | -49% | -48% | -43% | -29% |
| TQQQ, half kept in reserve for 20%+ dips | -90% | -89% | -85% | -81% | -80% | -80% | -77% | -58% |

## 3. What this means

* **Buy-and-hold TQQQ is the highest-return rule after 2009, and the least stable.** Every start year saw the account
  fall 62-93%. Starting in 2000 (or 2003), ten years of monthly buying ended *below* the money put in (-8%/yr) after
  a -93% fall; QQQ itself made +3%/yr over the same years.
* **Start timing matters a lot for leveraged accumulation**: a 2009 or 2012 start made 44-57%/yr over ten years; a
  2000 start lost money. Nobody knows in advance which kind of decade lies ahead.
* **The 200-day trend filter with volatility sizing caps the damage**: worst fall 35-45% in every start year, never
  far below the money put in after the first years, at the cost of lower returns in long bull markets.
* **Buying dips from a cash reserve helps after short, sharp falls** (2018, 2020, 2022 starts: 34%/yr) but **not in
  long bear markets** (2000, 2008): the reserve is spent at -20% and the market keeps falling to -80%.
* **A fixed 50/50 mix with T-bills** (about 1.5x exposure, rebalanced quarterly) roughly halves the falls but still
  lost 50-64% in the big bear markets.
