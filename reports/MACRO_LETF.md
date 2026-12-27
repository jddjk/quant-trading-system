# Leveraged ETFs by macro conditions and trends: study and strategy

> **Correction, 2026-12-27:** the financial conditions index (NFCI) used here is re-estimated later, so these backtests
> contain some hindsight: about 0.5 to 3 points a year, most of it from early 2020. Without it the macro overlays
> show no gain since 2016. Details: [macro_letf/NFCI_CHECK.md](macro_letf/NFCI_CHECK.md).

Question: trade only leveraged ETFs (SOXL, TQQQ, gold miners, long Treasuries, REITs, ...) according to the
macro-economy and trends, and maximise accuracy and return. Also: is it better to enter a step early?

Reproduce: `python -m qts.macro_letf.research` (ML + rules), `python -m qts.macro_letf.report` (chart).
Code: `qts/macro_letf/`, live strategy `qts/strategies/macro_letf.py` (`macro_trend_tqqq`).

![equity](macro_letf/equity.png)

## 1. Data

* **12 asset classes**, each traded through one leveraged ETF: TQQQ (Nasdaq-100 3x), UPRO (S&P 500 3x),
  SOXL (semis 3x), TNA (small caps 3x), FAS (financials 3x), CURE (health care 3x), ERX (energy 2x),
  EDC (emerging markets 3x), DRN (REITs 3x), TMF (20y+ Treasuries 3x), UGL (gold 2x), NUGT (gold miners 2x).
* **History rebuilt from the 1x index** before the ETFs existed (most launched 2009-2010), so the study covers
  2006-2026, including 2008:
  `r = L x r_index - (L-1) x T-bill - drag`, compounded daily like the funds, so volatility decay is exact.
  The drag (fees + swap costs) is fitted on each fund's last 3 years:

| Asset | Product | Leverage | Drag/yr | Correlation with real fund | Tracking error/yr |
|---|---|---|---|---|---|
| nasdaq100 | TQQQ | 3x | 3.3% | 0.9998 | 1.6% |
| sp500 | UPRO | 3x | 3.1% | 0.9984 | 2.9% |
| semis | SOXL | 3x | 7.2% | 0.9991 | 5.6% |
| small_caps | TNA | 3x | 2.8% | 0.9993 | 2.3% |
| financials | FAS | 3x | 3.1% | 0.9983 | 2.8% |
| healthcare | CURE | 3x | 3.2% | 0.9986 | 2.4% |
| energy | ERX | 2x | 2.0% | 0.9986 | 2.4% |
| emerging | EDC | 3x | 3.7% | 0.9988 | 3.0% |
| real_estate | DRN | 3x | 1.2% | 0.9931 | 5.7% |
| long_treasury | TMF | 3x | 3.3% | 0.9984 | 2.2% |
| gold | UGL | 2x | 2.9% | 0.9979 | 2.9% |
| gold_miners | NUGT | 2x | 3.2% | 0.9992 | 3.4% |

* **Macro (FRED), each delayed by its real publication lag:** yield curve (10y-3m, 10y-2y), 2y/10y yield changes,
  real yields, breakevens, fed funds, Baa credit spread, jobless claims, unemployment (Sahm rule), CPI level and
  acceleration, industrial production, building permits, financial conditions (NFCI); plus VIX, dollar, oil,
  copper/gold. (FRED only has the ICE high-yield spread since 2023, so the Baa spread is used.)
* **Costs:** 0.25% commission + 0.05% spread per trade; trades fill the day after the decision.
* **Development 2006-2018, holdout 2019-2026.**

## 2. How the leveraged ETFs behaved in each macro regime (2002-2026)

Annualised **compounded** excess return over T-bills (what a holder actually earns, including decay):

| Regime (share of days) | TQQQ | UPRO | SOXL | TNA | FAS | EDC | DRN | TMF | UGL | NUGT |
|---|---|---|---|---|---|---|---|---|---|---|
| Goldilocks: growth up, inflation down (11%) | +60% | +54% | +68% | +66% | +57% | +84% | +17% | -32% | +4% | +8% |
| Reflation: growth up, inflation up (52%) | +8% | +9% | -2% | 0% | +2% | +1% | +6% | -14% | +9% | -21% |
| Growth down, inflation down (9%) | +48% | +42% | +37% | +46% | -16% | +39% | +30% | +34% | +21% | +48% |
| Stagflation: growth down, inflation up (14%) | -32% | -50% | -116% | -83% | -132% | -127% | -90% | +23% | +2% | -61% |
| S&P 500 above its 200-day average | +22% | +15% | +6% | +6% | +5% | -1% | +8% | -1% | +9% | -20% |
| S&P 500 below its 200-day average | -23% | -14% | -55% | -21% | -81% | -16% | -51% | -18% | +9% | +7% |

* **Stagflation destroys leveraged equity**; it is the one regime to avoid. Long bonds (TMF) and gold held up.
* **"Growth down, inflation down" was good for equities**: markets bottom while the economy still looks weak
  (easing, falling inflation). The economy lags the market.
* **High-volatility sectors (SOXL, EDC, FAS, DRN, NUGT) decay far more than TQQQ**, even when their index rises.
* Arithmetic averages (often quoted) look much better for leveraged ETFs in volatile periods and are misleading.

## 3. Can a model predict which leveraged ETF to hold? (accuracy)

Walk-forward LightGBM (retrained quarterly, purged), predicting each product's next-month excess return:

| Model | AUC (0.5 = coin flip) | Sign accuracy | Top pick positive | Rank IC |
|---|---|---|---|---|
| ML technical only | 0.493 | 51.3% | 53.7% (base 55.4%) | 0.005 |
| ML technical + macro | 0.524 | 52.9% | 55.4% (base 55.4%) | 0.026 |
| ML technical + macro + inverse | 0.552 | 54.5% | 48.5% (base 49.1%) | 0.094 |
| ML macro only | 0.528 | 53.4% | 54.8% (base 55.4%) | 0.036 |

**No.** Accuracy is barely above chance and the returns (table 4) are poor and change sign with the random
seed. 12 assets x 20 years is ~240 independent monthly outcomes per asset: far too little for a flexible model.
The stock model works because it compares ~100 stocks every day. I did not keep any ML variant.

## 4. Strategies, 2006-2026 (all after costs)

| Strategy | CAGR | Sharpe | Max DD | 2006-18 | 2019-26 | Trades/yr (x account) |
|---|---|---|---|---|---|---|
| Buy & hold TQQQ | 23.4% | 0.63 | **-95%** | 15.5% | 37.7% | 0 |
| QQQ (1x) | 15.2% | 0.68 | -53% | 11.5% | 21.4% | 0 |
| Equal weight all 12 | 11.6% | 0.44 | -92% | 3.9% | 25.4% | 2.3 |
| ML rotation, technical + macro (top-2) | -0.5% | 0.26 | -98% | -13.5% | 25.5% | 20 |
| ML rotation, macro only | 4.0% | 0.34 | -96% | -12.8% | 39.3% | 14 |
| Regime-statistics rotation (macro + trend) | 8.6% | 0.38 | -82% | -0.8% | 26.0% | 24 |
| Dual momentum top-2 (trend-confirmed) | 11.7% | 0.45 | -69% | 10.9% | 13.1% | 18 |
| Macro quadrant rule ("early" only) | 16.5% | 0.52 | -70% | 14.0% | 20.6% | 15 |
| TQQQ + 200-day trend | 19.6% | 0.58 | -70% | 17.1% | 23.8% | 2.5 |
| TQQQ + 200-day trend + 45% volatility sizing | 21.5% | 0.65 | -55% | 18.9% | 25.9% | 3.2 |
| **`macro_trend_tqqq`** (+ stagflation half, early re-entry, TMF/UGL defence) | **23.1%** | **0.69** | **-48%** | 18.8% | 30.4% | 5.1 |

* **Rotating among many leveraged ETFs loses**: each switch pays 0.3% x 2 on a 3x product, and the
  high-volatility sectors decay. Concentrating on the most robust one (Nasdaq-100) with a trend filter wins.
* **Volatility sizing** (smaller position when TQQQ is turbulent) is the single most useful addition: same
  return, drawdown -70% -> -55%.
* **Macro overlays add a little** (+1.6 points/yr, drawdown -55% -> -48%), mostly by halving size in stagflation.
  This is within backtest noise, and the regime table in section 2 used the whole period, so treat it as a
  modest, plausible improvement rather than a proven one.
* The packaged strategy, run through the main engine with real TQQQ prices (2011-2026), gives 27.2%/yr,
  max DD -52% (research version over the same years: 25.2%, -48%).

Calendar years (%):

| | 2006 | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| macro_trend_tqqq (final) | -13 | 18 | 2 | 64 | 20 | -29 | 11 | 130 | 36 | 2 | -12 | 111 | -2 | 74 | 64 | 57 | -33 | 104 | 47 | 14 | -21 |
| TQQQ trend + vol 45% (no macro) | -3 | 30 | -24 | 83 | 25 | -31 | 16 | 130 | 36 | -10 | -17 | 111 | 10 | 58 | 41 | 59 | -29 | 84 | 50 | 11 | -20 |
| Macro quadrant rule (early only) | -8 | -21 | -15 | 187 | 43 | 36 | 13 | 82 | 17 | -40 | 23 | 43 | -38 | 53 | 2 | 38 | -52 | 44 | 29 | 64 | 38 |
| Buy & hold TQQQ | -9 | 36 | -88 | 194 | 50 | -10 | 49 | 136 | 55 | 15 | 9 | 115 | -21 | 130 | 110 | 81 | -79 | 196 | 57 | 34 | 9 |
| QQQ (1x) | 4 | 19 | -42 | 55 | 20 | 4 | 18 | 37 | 19 | 9 | 7 | 33 | -0 | 39 | 48 | 27 | -33 | 55 | 26 | 21 | 11 |

Expect losing years (2011, 2022, 2026 so far): a 200-day trend filter is whipsawed when the market chops
around its average.

## 5. Early vs late: timing at major turning points

Days after each market top until leveraged equity exposure was halved (and the Nasdaq-100 move by then), and days
after each bottom until exposure was rebuilt (and the rebound missed):

| Event | Macro signals ("early") | 200-day trend ("late") | `macro_trend_tqqq` |
|---|---|---|---|
| GFC top | 10 days, QQQ -2% | 91 days, QQQ -12% | 45 days, QQQ -7% |
| 2011 top | 39 days, QQQ -6% | 53 days, QQQ -6% | 39 days, QQQ -6% |
| 2015 top | 28 days, QQQ -2% | 35 days, QQQ -14% | 29 days, QQQ -3% |
| 2018 top | 62 days, QQQ -13% | 41 days, QQQ -8% | 41 days, QQQ -8% |
| Covid top | 14 days, QQQ -8% | 28 days, QQQ -25% | 14 days, QQQ -8% |
| 2022 bear top | 40 days, QQQ -0% | 69 days, QQQ -15% | 40 days, QQQ -0% |
| GFC bottom | 1 days, QQQ +6% | 59 days, QQQ +33% | 59 days, QQQ +33% |
| 2011 bottom | 10 days, QQQ +12% | 10 days, QQQ +12% | 10 days, QQQ +12% |
| 2016 bottom | 39 days, QQQ +12% | 39 days, QQQ +12% | 39 days, QQQ +12% |
| 2018 bottom | 67 days, QQQ +22% | 44 days, QQQ +19% | 44 days, QQQ +19% |
| Covid bottom | already in | 24 days, QQQ +25% | 59 days, QQQ +34% |
| 2022 bottom | already in | 113 days, QQQ +19% | 113 days, QQQ +19% |

* **At tops, macro signals really are earlier**: they cut after Nasdaq-100 moves of 0% to -13%, the 200-day trend
  only after -6% to -25%. `macro_trend_tqqq` inherits most of that (0% to -8%), because stagflation halves the
  position before the trend breaks.
* **At bottoms, the picture is mixed**: macro was in early in 2009, 2020 and 2022, but late in 2016 and 2018.
  The trend rule missed +12% to +33% of every rebound. `macro_trend_tqqq` re-enters like the trend rule (its
  early re-entry is deliberately small).
* **But being early is expensive in between.** Macro turns negative often without a crash (2011, 2015-16,
  2019, 2022-24 inverted curve with no recession). Each false alarm with a 3x product means selling, paying fees,
  and missing a rally. Net, the early rule earned 16.5%/yr vs 21.5% for trend + volatility sizing.

**My view:** for leveraged ETFs, use the economy to set **how much** risk to take, gradually (half size in
stagflation, small early re-entry when inflation and conditions ease), and use **price trend** to decide **whether**
to hold. Prices already anticipate the economy by 6-9 months, so "a step early" relative to the economy is
roughly what the 200-day trend gives you. Being early relative to the market itself has, historically, mostly
meant false alarms. With 3x leverage, a wrong early move costs about three times as much.

## 6. Caveats

* Histories before 2009-2010 are rebuilt, not traded; tracking is close (correlation >= 0.993) but not exact.
* Macro data is used with publication delays but not first-release vintages; revisions add a little hindsight.
* The 20-year sample contains only ~6 major cycles; every rule here is fitted to few events.
* Leveraged ETFs can lose most of their value quickly; `macro_trend_tqqq` still fell 48% at its worst.
* Korean rules: leveraged ETFs need the course and deposit on Toss. Inverse products (SQQQ, SOXS, DUST, GDXD,
  TMV) were tested as extra choices in the ML rotation and did not help; GDXU/GDXD are ETNs (issuer credit risk)
  with history only since 2020, so they are not used.
