# High-risk tiers with leveraged ETFs (v4_risk1/2/3)

Three strategies with increasing risk, tested on the same data, costs and execution as everything
else (walk-forward 2016-01-04 to 2026-11-06, weekly rebalancing plus daily trend checks, next-open
fills). Reproduce with `python -m qts.analysis.evaluate --set risk --out reports/risk_tiers`.

## Design (fixed before testing)

| Tier | ML stock book | Leveraged-ETF sleeve | Product leverage | Max gross exposure |
|---|---|---|---|---|
| `v4_risk1_130` | 70% | 30% | 2x | ~130% |
| `v4_risk2_220` | 40% | 60% | 3x | ~220% |
| `v4_risk3_300` | 0% | 100% | 3x | ~300% |

Sleeve rules (`qts/strategies/leveraged.py`, universe in `qts/letf.py`, 13 themes: Nasdaq-100, S&P 500,
semis, tech, small caps, financials, healthcare, biotech, industrials, real estate, homebuilders, gold,
long Treasuries):

* **Theme diversification:** at most 5 themes at once, at most 30% of the sleeve per theme,
  inverse-volatility weighted.
* **Trend filter:** a theme is held only while its product is above its own 200-day average.
  Breaking below triggers a sale at the next open (checked daily).
* **Ranking:** among trending themes, the strongest 3/6/12-month momentum wins. Empty slots go to SHY (T-bills).
* **Liquidity:** products trading < $2M/day are skipped. A theme's 3x product held at 2/3 weight replaces an
  illiquid 2x product. The sleeve never uses more capital than allotted, so there is no hidden margin.

## Results

![tiers](risk_tiers/risk_tiers_equity.png)

| 2016-2026 | CAGR | Volatility | Sharpe | Max DD | 2016-20 CAGR | 2021-26 CAGR | Worst day |
|---|---|---|---|---|---|---|---|
| v3_alpha_trend (100%, reference) | 24.2% | 19% | 1.12 | -27.8% | 28.7% | 20.7% | -8.6% |
| v3_alpha_trend_lev130 (margin) | 29.7% | 25% | 1.11 | -34.4% | 36.0% | 24.9% | -8.8% |
| **v4_risk1_130** | **29.1%** | 24% | **1.10** | **-34.4%** | 35.5% | 24.3% | -8.4% |
| v4_risk2_220 | 30.6% | 33% | 0.93 | **-49.2%** | 40.8% | 23.0% | -11.5% |
| v4_risk3_300 | 25.9% | 39% | 0.75 | -46.8% | 31.3% | 22.2% | -15.9% |
| QQQ | 18.8% | 22% | 0.81 | -35.1% | 24.5% | 14.4% | -12.0% |
| TQQQ buy & hold | 34.5% | 66% | 0.76 | **-81.7%** | 59.2% | 17.3% | -34.5% |

Calendar years (%):

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v4_risk1_130 | 31.5 | 45.9 | 5.7 | 31.6 | 70.6 | 32.5 | **-31.3** | 30.8 | 40.3 | 70.7 | 22.2 |
| v4_risk2_220 | 31.1 | 81.0 | -1.8 | 35.7 | 74.3 | 43.4 | **-46.0** | 34.9 | 46.4 | 73.5 | 23.0 |
| v4_risk3_300 | 17.2 | 95.2 | -10.9 | 34.8 | 41.7 | 55.7 | **-41.3** | 43.2 | 28.3 | 50.1 | 23.5 |
| QQQ | 9.4 | 32.7 | -0.1 | 39.0 | 48.4 | 27.4 | -32.6 | 54.9 | 25.6 | 20.8 | 7.2 |

Worst drawdowns inside crises:

| | Q4 2018 | COVID 2020 | 2022 | Spring 2025 |
|---|---|---|---|---|
| v4_risk1_130 | -20.0% | -33.4% | -32.4% | -21.5% |
| v4_risk2_220 | -21.1% | -39.2% | -46.7% | -21.7% |
| v4_risk3_300 | -20.2% | -37.6% | -41.5% | -16.8% |
| TQQQ buy & hold | -57.5% | -69.9% | -81.0% | -56.8% |

## What this says

1. **More leverage stops paying beyond about 1.3x.** Tier 2 earns 1.5 points/yr more than tier 1 for a 15-point
   deeper drawdown; tier 3 earns *less* than tier 1. Daily-reset 3x products lose value in choppy markets
   (volatility decay), and the trend filter's whipsaws add to it. **Tier 1 has the best risk/return of the three**,
   matching v3 with margin, without needing a margin account.
2. **Theme diversification and the trend filter roughly halved the damage** vs TQQQ buy & hold (-41% to -49% vs -81%),
   but **cannot prevent fast crashes**: the 200-day filter reacts too slowly for COVID-speed falls (-33% to -39%).
3. All tiers beat QQQ in both halves of the sample. They share the same caveats as v3: the stock universe is
   hindsight-biased, this was an exceptional decade for US tech, and live results usually trail backtests.
4. TQQQ buy & hold has the highest backtest CAGR only because 2016-2026 was the best Nasdaq decade on record.
   An -82% drawdown needs +455% to recover.

## Practical notes

* Leveraged ETFs reset daily: they track 2x/3x of *daily* moves, not of longer-period returns. Holding costs are about
  0.9-1%/yr in expense ratio (already in the prices used here).
* Some brokers require extra steps before buying overseas leveraged ETFs. Korea, for example, has introduced
  pre-trading education requirements for retail investors. Check with your broker.
* Broker mirroring: tier 3 holds up to 30% in one ETF, above the default 15% per-order cap. Raise it deliberately
  with `QTS_MAX_ORDER_FRAC=0.35` if you mirror tier 3.
* Paper accounts for all three tiers started at the 2026-11-06 close (`paper/LEADERBOARD.md`).
