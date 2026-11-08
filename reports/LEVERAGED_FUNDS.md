# Leveraged index ETFs (TQQQ & co.) vs our strategies, incl. monthly investing (DCA)

Reproduce: `python -m qts.analysis.leveraged_funds`.

## What "130%" and "220%" mean

It is the **market exposure per dollar of your own money** (gross exposure). With $10,000:

| Strategy | How the money is split | Exposure |
|---|---|---|
| `v3_alpha_trend` / `v5_deep_100` | $10,000 in ~20 stocks | $10,000 = **100%** |
| `v4_risk1_130` / `v5_deep_ens_130` | $7,000 in stocks + $3,000 in **2x ETFs** (each $1 moves like $2 of the index) | 7,000 + 3,000 x 2 = $13,000 = **130%** |
| `v4_risk2_220` / `v5_deep_ens_220` | $4,000 in stocks + $6,000 in **3x ETFs** | 4,000 + 6,000 x 3 = $22,000 = **220%** |
| `v3_alpha_trend_lev130` | $10,000 of your money + $3,000 **borrowed from the broker (margin)** | $13,000 = **130%** |

* The 2x/3x ETFs are **standard exchange-listed products** (e.g. QLD, SSO, SOXL, TQQQ, FAS, CURE), bought like any
  stock in a normal account. The fund does the borrowing internally. **You can lose at most what you put in**:
  no margin calls, no debt.
* Only `v3_alpha_trend_lev130` uses a **margin loan** (needs a margin account; you pay interest, and in theory
  losses can exceed the deposit).
* So "130%" means a 1% market move changes the account by about 1.3%, not that you invest more than you own.
* Daily-reset products track 2x/3x of each **day's** move. Over longer periods they lose value in choppy markets
  ("volatility decay"), which is why the risk tiers only hold them while their trend is up.

## 1. Lump sum, January 2016 to November 2026

| | CAGR | Sharpe | Max DD | Calmar | CAGR 16-20 | CAGR 21-26 | 2022 | COVID DD | $100k -> |
|---|---|---|---|---|---|---|---|---|---|
| QLD (2x Nasdaq-100) | 29.2% | 0.76 | -63.7% | 0.46 | 43.9% | 18.5% | -60.5% | -51.7% | $1.61M |
| TQQQ (3x Nasdaq-100) | 34.5% | 0.76 | **-81.7%** | 0.42 | 59.2% | 17.3% | **-79.1%** | -69.9% | $2.46M |
| SSO (2x S&P 500) | 22.3% | 0.70 | -59.3% | 0.38 | 25.1% | 20.5% | -39.0% | -59.3% | $882k |
| UPRO (3x S&P 500) | 27.3% | 0.69 | -76.8% | 0.36 | 31.4% | 24.8% | -56.8% | -76.8% | $1.36M |
| SOXL (3x semiconductors) | 36.6% | 0.81 | **-90.5%** | 0.41 | 80.8% | 7.8% | -85.7% | -80.4% | $2.93M |
| QQQ | 18.8% | 0.81 | -35.1% | 0.54 | 24.5% | 14.4% | -32.6% | -28.6% | $646k |
| SPY | 14.6% | 0.75 | -33.7% | 0.43 | 15.4% | 14.1% | -18.2% | -33.7% | $435k |
| **v5_deep_100** | 30.1% | **1.27** | **-23.8%** | **1.27** | 26.1% | **34.0%** | -15.7% | -21.2% | $1.72M |
| v5_deep_ens_130 | 33.4% | 1.21 | -41.3% | 0.81 | 37.8% | 30.0% | -36.9% | -33.1% | $2.25M |
| v3_alpha_trend | 24.2% | 1.12 | -27.8% | 0.87 | 28.7% | 20.7% | -22.4% | -27.1% | $1.04M |
| v4_risk1_130 | 29.1% | 1.10 | -34.4% | 0.85 | 35.5% | 24.3% | -31.3% | -33.4% | $1.59M |

## 2. Monthly investing: $1,000 on the first trading day of every month, 2016-2026 ($131,000 in total)

![dca](leveraged_funds_dca.png)

| | Final value | Final / invested | Money-weighted return/yr | Worst account drop | Worst point vs money put in |
|---|---|---|---|---|---|
| TQQQ | $857k | 6.5x | 32.2% | **-80.6%** | -28.1% |
| QLD | $671k | 5.1x | 28.1% | -61.3% | -19.3% |
| UPRO | $597k | 4.6x | 26.2% | -76.5% | -47.4% |
| SOXL | $686k | 5.2x | 28.5% | **-90.1%** | -34.2% |
| SSO | $462k | 3.5x | 21.9% | -58.8% | -27.4% |
| QQQ | $381k | 2.9x | 18.6% | -30.4% | -9.9% |
| SPY | $303k | 2.3x | 14.7% | -32.7% | -7.6% |
| **v5_deep_100** | **$918k** | **7.0x** | **33.4%** | **-23.2%** | **-6.2%** |
| v5_deep_ens_130 | $953k | 7.3x | 34.0% | -35.7% | -7.6% |
| v3_alpha_trend | $525k | 4.0x | 24.0% | -26.1% | -7.1% |
| v4_risk1_130 | $705k | 5.4x | 29.0% | -32.6% | -7.9% |

So yes: **DCA into TQQQ did very well in 2016-2026** (6.5x the money put in), along with every 2x/3x fund. But the
account fell 81% on the way (2022), and at one point was 28% below the money paid in.

## 3. Is that typical? 40 years of simulated history (1986-2026)

TQQQ only exists since 2010, a period with no long bear market. To see other decades, 2x/3x funds were simulated
from the Nasdaq-100 and S&P 500 indexes since 1985 (daily reset, financing at the T-bill rate, 0.95%/yr fee).
**Check:** over 2010-2026 the simulation gives 37.2%/yr vs TQQQ's actual 39.3% (daily correlation 0.999). It is
slightly conservative because it omits index dividends.

Whole period, lump sum (1985-2026):

| | CAGR | Max drawdown |
|---|---|---|
| Nasdaq-100 1x | 14.3% | -82.9% |
| Nasdaq-100 2x | 17.2% | -98.9% |
| **Nasdaq-100 3x** | **13.4%** (lower than 1x!) | **-99.97%** |
| S&P 500 1x / 2x / 3x | 9.4% / 11.0% / 9.7% | -57% / -91% / -99% |

10-year monthly-investing plans, by start year:

![rolling](leveraged_funds_rolling.png)

* Nasdaq **3x lost money in 8 of 32** ten-year plans (start years 1992-1997, 1999, 2000). Nasdaq **1x lost money
  in only 1** (1999).
* Worst: a plan started in **1999** kept **15%** of the money put in with 3x (36% with 2x, 74% with 1x).
* The best plans (start 1989-1990, 2008-2012) multiplied money 10-130x with 3x: the outcome depends on which
  decade you happen to live through.

| DCA period | Nasdaq 1x | Nasdaq 2x | Nasdaq 3x | S&P 3x |
|---|---|---|---|---|
| 2000-2002 (dot-com bust) | 0.57x | 0.33x | **0.22x** | 0.35x |
| 2007-2009 (financial crisis) | 1.12x | 1.13x | 1.14x | 0.79x |
| 2000-2012 (both) | 1.57x | 1.56x | 1.33x | 0.76x |
| 2016-2026 (recent) | 2.78x | 4.85x | **6.21x** | 3.68x |

## Takeaways

1. "DCA into TQQQ works" is true **for the 2010s-2020s**, which were exceptional for the Nasdaq. Over 40 years,
   3x Nasdaq lost money in a quarter of all 10-year DCA plans and once went to essentially zero (-99.97%).
2. Monthly investing softens the timing risk but does not remove it. Volatility decay is a property of the products.
3. 2x is a more robust compromise than 3x (in the 40-year simulation it beat both 1x and 3x on lump-sum CAGR).
4. Our strategies reached similar or higher DCA results in 2016-2026 with a fraction of the drawdown
   (v5_deep_100: -23% vs TQQQ -81%), but they too are tested only on this favourable decade and a hindsight-chosen
   stock list.
5. If you want leveraged-ETF exposure, the risk tiers' approach (several themes, only while each is above its
   200-day average) cut 2022 losses roughly in half vs buy & hold. It still cannot prevent fast crashes.
