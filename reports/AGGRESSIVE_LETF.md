# Aggressive leveraged + inverse ETF strategies, with and without 2022

> **Correction, 2026-12-27:** the macro input NFCI contains hindsight, which adds an estimated 0.6 to 3 points a year
> to `macro_trend_tqqq_aggr`. Details: [macro_letf/NFCI_CHECK.md](macro_letf/NFCI_CHECK.md).

Constraint: Toss account (0.25% commission per trade, no short selling, so falls can only be played with
inverse ETFs). Rebuilt daily histories 2006-2026 (reports/MACRO_LETF.md), decisions at the close, fills the next
day, 0.3% cost per trade. "Ex-2022" skips calendar 2022's returns as requested; the full period is the honest
estimate. Reproduce: `python -m qts.macro_letf.aggressive`.

## 1. Results

| Strategy | Return/yr full | Sharpe | Worst fall | Return/yr ex-2022 | 2008 | 2022 | 2023-26 /yr |
|---|---|---|---|---|---|---|---|
| Buy & hold TQQQ | 23.4% | 0.63 | -95% | 35.0% | -89% | -79% | 64.6% |
| Buy & hold SOXL | 5.5% | 0.52 | -99% | 16.8% | -95% | -86% | 55.6% |
| `macro_trend_tqqq` (long only, 45% vol sizing) | 22.3% | 0.68 | -51% | 26.0% | -20% | -33% | 28.6% |
| **`macro_trend_tqqq_aggr`** (long only, 70% vol sizing) | **23.4%** | 0.66 | -56% | **28.6%** | -29% | -46% | 32.6% |
| long only, always full size | 22.5% | 0.64 | -57% | 27.9% | -29% | -48% | 31.7% |
| long/short: TQQQ above 200-day, SQQQ below | 9.6% | 0.39 | -69% | 11.2% | +3% | -17% | 2.3% |
| long/short, SQQQ only in a confirmed bear | 16.1% | 0.53 | -60% | 19.6% | -12% | -36% | 18.9% |
| TQQQ + SOXL long, SQQQ confirmed-bear short | 11.8% | 0.44 | -64% | 14.7% | -13% | -34% | 20.3% |

Stock model + leveraged ETFs (2016-2026, engine, after fees):

| Strategy | Full | Worst fall | Ex-2022 | Worst fall ex-2022 |
|---|---|---|---|---|
| `v8_deep_ens_220_fee` | 33.5% | -49% | 46.4% | -38% |
| `v8_mix_lev150_tqqq` | 29.3% | -41% | 38.0% | -27% |
| `v8_mix_stocks_tqqq` | 28.4% | -38% | 36.4% | -29% |
| TQQQ buy & hold | 35.6% | -82% | 64.0% | -70% |

## 2. Findings

* **Inverse ETFs lowered returns in every version.** A 3x inverse fund decays fastest exactly when it should
  pay: bear markets have violent rallies (2022 had several +10-20% Nasdaq rallies), and daily reset turns that
  chop into losses. Even restricted to confirmed bear markets, SQQQ lost money in 2022 (-36% for that variant,
  worse than staying in cash). Being short at the wrong moment with 3x is the fastest way to lose an account.
* **More leverage than ~3x on the Nasdaq-100 lowers long-run growth.** Best constant daily leverage (Kelly) on
  QQQ:

  | Period | Best leverage | Growth at 1x / 2x / 3x / 4x |
  |---|---|---|
  | 2006-2026 full | 3.0x | 14% / 21% / 24% / 21% |
  | ex-2022 | 3.75x | 17% / 27% / 33% / 34% |
  | ex-2008 & 2022 | 5.0x | 21% / 35% / 46% / 52% |

  Removing the bear years makes ever more leverage look optimal; including them, the curve is flat between 2x and
  3x and falls beyond. This is the main reason not to plan on ex-2022 numbers.
* **Volatility sizing is what makes 3x survivable**: full size in calm markets, smaller in turbulent ones. The
  70% setting earns more than 45% (+1.1 points/yr full, +2.6 ex-2022) for a deeper worst fall (-56% vs -51%).
* **SOXL adds volatility more than return** (its decay is ~3x TQQQ's), so it does not belong in the core.
* **The best return per unit of risk comes from mixing** the stock model with the leveraged-index trend
  strategy (`v8_mix_*`), not from more leverage.

## 3. Recommended architecture

1. **Signal**: slow trend state (index vs 200-day average) plus a macro risk scaler (half size in stagflation).
   Not a deep model: with a handful of leveraged products and 20 years there are too few independent outcomes
   (reports/MACRO_LETF.md section 3).
2. **Sizing**: volatility targeting = a time-varying fractional Kelly bet. Exposure = min(1, target vol / product
   vol); target 45% (balanced) to 70% (aggressive). Never above ~3x index exposure.
3. **Instrument**: TQQQ for leverage; inverse funds not used; TMF / UGL only as defence.
4. **Execution**: one decision a day, fee-aware no-trade band (10%), whole-share limit orders, extended hours
   optional (reports/INTRADAY.md: intraday trading lowers returns).
5. **Risk**: catastrophe breaker (e.g. 20%), and an account size where a -50% to -60% year is survivable.

## 4. Planning numbers

Long-run planning should use the full-period figures: ~22-24%/yr for the leveraged-ETF-only versions, ~28-34%/yr for
the stock + leveraged-ETF versions (2016-2026, a strong decade for US tech), with drawdowns of 40-60%. Ex-2022
figures (26-46%/yr) describe what happens if no bear market occurs, which no 10-year plan should assume.
