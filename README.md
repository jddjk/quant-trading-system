# Quant Trading System: multi-strategy research and paper trading

An implementation of the *Quantitative Trading System Plan* (v3 and the feasible parts of v4),
re-scoped into a testable system. Reviews of both plans:
**[docs/PLAN_REVIEW.md](docs/PLAN_REVIEW.md)** (v3) and **[docs/PLAN_V4_REVIEW.md](docs/PLAN_V4_REVIEW.md)** (v4).

**No real money is involved by default.** Several strategies each trade a simulated $100,000
account against real market data every US trading day, and publish their own track records.

| Where to look | What it shows |
|---|---|
| **[paper/LEADERBOARD.md](paper/LEADERBOARD.md)** | **Live forward paper-trading results of all strategies**, updated after each US close |
| **[docs/VERSION_HISTORY.md](docs/VERSION_HISTORY.md)** | **Version history (v1-v8), fee-inclusive backtest results, paper results so far, repository incidents** (Korean) |
| [reports/gmacro/GMACRO.md](reports/gmacro/GMACRO.md) | Global-macro signal stacking (95 point-in-time macro signals, 32 ETFs), oracle and ablations, VRP/macro-gated put writing (Korean) |
| [reports/value/VALUE.md](reports/value/VALUE.md) | Value (undervalued-stock) strategies on survivorship-free data since 1963 and on real value ETFs since 2004: selection 1963-99, holdout 2000-26 (Korean) |
| [reports/value/VALUE_STOCKS.md](reports/value/VALUE_STOCKS.md) | Stock-level value and value traps from SEC point-in-time filings: warning signs that predict bankruptcies and delistings (survivorship-free), and whether they improve returns (Korean) |
| [docs/CLUSTER.md](docs/CLUSTER.md) | Running research grids on this PC or a Slurm cluster (Korean) |
| [reports/stacking/STACKING.md](reports/stacking/STACKING.md) | Signal-stacking research: oracle bounds by holding period, signal IC by regime, adaptive stackers in the Engine after fees, hindsight check (Korean) |
| **[_agent/README.md](_agent/README.md)** | **Remote agent on this PC: `_agent\start_runner.bat` (Remote Control from your phone, continuous local backtest validation, cloud offload)** (Korean) |
| `paper/<strategy>/REPORT.md` | One account: NAV vs SPY/QQQ/60-40, holdings, regime, queued orders |
| [reports/COMPARE.md](reports/COMPARE.md) | Walk-forward backtest of every strategy over the same period |
| **[reports/LEVERAGED_FUNDS.md](reports/LEVERAGED_FUNDS.md)** | **TQQQ, QLD, UPRO, SOXL... vs our strategies; monthly investing (DCA); 40-year simulation; what 130%/220% means** |
| **[reports/SUMMARY.md](reports/SUMMARY.md)** | **Interim summary: all strategies in one table + recommendation** |
| **[docs/TOSS_SETUP.md](docs/TOSS_SETUP.md)** | **Connect a strategy to your Toss Securities account (safety rules, Korean instrument policy)** |
| **Desktop app** | **`python -m qts app --install` once: "QTS Dashboard" on the desktop and in the Start menu opens the dashboard in its own window. Settings tab: start with Windows, watchlist, default account, chart interval, updates** |
| Dashboard | `python -m qts gui`: progress, holdings with reasons, ranked candidates, orders; ticker search (TradingView chart, every model's rank, rank among ~1,600 US stocks with reasons, filings); full rankings; all research reports; market / model / sector heatmaps. Tickers link to TradingView and show the full name on hover; the search bar at the top (press /) opens tickers as closable tabs above the page; the magnifier opens a ticker over the page (no reload); the strategy account is remembered (default: best after fees). Every model's rank, P(top/bottom), 20-day target and good / bad-case prices for any ticker: stocks outside the 100-stock lists (and ETFs) get what-if scores from all models, computed by one queued low-priority background worker and shown model by model. Ticker tabs close with the x that appears on hover. ETFs, ETNs and leveraged products show what they track and hold (leveraged / swap-based funds are looked through to their underlying: SOXL -> SOXX, TQQQ -> QQQ, NVDL -> NVDA; full daily holdings for SPDR funds, Yahoo's top 10 otherwise), each holding one click from its chart. **Market breadth & flows**: S&P 500 advance/decline, share above 20/50/200-day averages, new highs/lows, McClellan, up-volume share and dollar volume vs average (live in the session), sectors and movers, ETF money-flow proxies, sector rotation, leveraged bull/bear volume, CFTC futures positioning of asset managers / hedge funds / dealers. **Macro**: ~80 indicators (rates, curve, inflation, credit spreads, net liquidity, vol, FX, commodities, growth, labour) with changes, 3-year z-score and 10-year percentile; correlation map, pair explorer (rolling correlation, lead/lag) and a point-in-time test of each indicator against the index's next days; a **Volatility & credit stress** view (VIX, VIX futures curve from Cboe settlements, credit gauges with a stress percentile, past VIX spikes / crashes, and a test of which gauges moved first). **Signal lab**: mix the models' 43 signals (or your own) with your weights and see IC, quantile returns, decay, signal correlations, two-signal grids and weights fit on one period and tested on the next. Market and macro data refresh in a hidden background process (`python -m qts.gui.marketwatch --status`) |
| Background runner | `python -m qts service --start` (or Settings tab): the autopilot without a window at low priority, paper only: daily paper step, hourly model re-evaluation in the US session, intel, screens; optional start with Windows |
| **[docs/LOCAL_AUTOPILOT.md](docs/LOCAL_AUTOPILOT.md)** | **Run paper trading automatically on your own computer** |
| **[reports/V5_AND_DEEP.md](reports/V5_AND_DEEP.md)** | **Plan v5 (made realistic) and the deep-learning strategies** |
| **[reports/RISK_TIERS.md](reports/RISK_TIERS.md)** | **The three leveraged-ETF risk tiers compared (returns, drawdowns, crises)** |
| **[reports/DIAGNOSTICS.md](reports/DIAGNOSTICS.md)** | **Where losses came from, what ate the return, counterfactuals, and why v3** |
| [docs/STRATEGIES.md](docs/STRATEGIES.md) | **How to add or swap models/logic without touching existing strategies** |
| [docs/BROKERS.md](docs/BROKERS.md) | **How to connect a strategy to a broker account** (paper first, then live) |

## Strategies

| Name | Idea |
|---|---|
| `v1_decile_lgbm` | Original MVP: LightGBM 10-decile forecasts, regime-adaptive convex optimizer |
| `v2_residual_robust` | v4 upgrades: IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO, Conformal PID |
| `base_momentum_12_1` | Baseline: classic momentum with the same regime bands (is the ML useful?) |
| `base_regime_qqq` | Baseline: QQQ + regime engine (is the regime engine useful?) |
| **`v3_alpha_trend`** | v1's ML selection, fully invested, slow 200-day trend insurance (built from the diagnostics) |
| **`v3_alpha_trend_lev130`** | same at 1.3x on margin: higher return target, deeper drawdowns |

| `v4_risk1_130` | **Risk tier 1:** 70% ML stocks + 30% in 2x leveraged theme ETFs (~130% exposure, no margin) |
| `v4_risk2_220` | **Risk tier 2:** 40% ML stocks + 60% in 3x leveraged theme ETFs (~220%) |
| `v4_risk3_300` | **Risk tier 3 (extreme):** 100% in 3x leveraged theme ETFs (~300%) |

| `v5_meta_kelly_shift` | Plan v5 made realistic: shift-damped quarter-Kelly across 4 daily sleeves (best drawdown) |
| `v5_deep_100` / `v5_deep_ens_100` | **Deep model** (RevIN + transformer + market-gated FiLM + cross-stock attention), fully invested |
| `v5_deep_ens_130` / `v5_deep_ens_220` | Deep ensemble with 2x / 3x theme-ETF leverage (highest return tier: 220%) |

| `v6_adaptive_100` | Deep model + **market-state exposure** (bull 100% concentrated / sideways 90% / bear 45%), sector money-flow tilt, live news-sentiment tilt. No leverage |
| `v6_adaptive_lev150` | Same, plus a TQQQ slice in confirmed bull markets (~150% exposure, no margin) |
| `macro_trend_tqqq` | Leveraged ETFs only, no stocks: TQQQ by 200-day trend + volatility sizing, macro overlays (stagflation half size, early re-entry, TMF/UGL defence). See [reports/MACRO_LETF.md](reports/MACRO_LETF.md) |
| `macro_trend_tqqq_vix` | Forward test: same rules with the VIX's 13-week change instead of the NFCI, whose history is revised. See [NFCI_CHECK](reports/macro_letf/NFCI_CHECK.md) |
| `v7_deep_fee` / `v7_adaptive_fee` / `v7_adaptive_fee_lev150` | Fee-aware versions (Toss 0.25% commission in the optimizer); v7_adaptive drops the sector-flow tilt, which raised drawdowns |

**Why v3:** [reports/DIAGNOSTICS.md](reports/DIAGNOSTICS.md) shows that v1/v2's regime de-risking cost about
8%/yr vs QQQ (detected stress *after* drops and missed rebounds). It also shows that much of any
"beats QQQ" backtest comes from the hand-picked universe. Read section 4 there before trusting high CAGRs.

Strategies are **immutable once trading**: each paper account is pinned to its strategy's
fingerprint, and golden tests in CI protect frozen strategies from accidental changes in shared
code. New ideas get new names (JSON variant or Python plug-in); see [docs/STRATEGIES.md](docs/STRATEGIES.md).

## Download the app (no Python needed)

Go to **Releases** and download the zip for your system (`qts-windows-x64`, `qts-macos-arm64`,
`qts-linux-x64`). Unzip it and run `qts` (`qts.exe` on Windows):

* Double-click (or run with no arguments) for a menu: update paper accounts, leaderboard,
  backtests, today's regime.
* Your accounts and data live in `~/QTS` (`C:\Users\<you>\QTS` on Windows). Set `QTS_HOME` to
  change it.
* Run "Update all paper accounts" once per weekday after the US close (16:00 New York). Missed days
  are caught up automatically.
* Unsigned app: on Windows click *More info -> Run anyway*. On macOS run
  `xattr -dr com.apple.quarantine qts` once inside the unzipped folder.
* Custom strategies: put JSON files in `~/QTS/strategies/` or Python plug-ins in `~/QTS/plugins/`.

The local app runs its own accounts, separate from the ones published in this repository.

## How it works

```
Yahoo (daily OHLCV, dividends, splits, VIX/VIX3M) + FRED (curve, 10y)
  -> 45 causal features (daily + in-progress-week, rank-normalised)       qts/features
  -> regime engine: Bull / Transition / Shock (VIX term structure, trend,  qts/regime
     credit, BOCPD, Mahalanobis + sliced-Wasserstein shift), hysteresis
  -> STRATEGY PLUG-IN (model + scoring + portfolio construction)           qts/strategies
  -> event engine: decide at close, fill at next open, spread + sqrt       qts/engine.py
     impact, dividends (DRIP / dry powder), splits, hard-stop watchdog
  -> paper accounts + reports | optional broker mirroring                  qts/paper, qts/brokers
```

The **same engine** runs backtests, simulated paper accounts and broker mirroring.

## Running from source

```bash
pip install -r requirements.txt
```

```bash
python -m pytest -q tests
```

```bash
python -m qts strategies
```

```bash
python -m qts compare --start 2016-01-04
```

```bash
python -m qts paper run
```

```bash
python -m qts broker plan --strategy v1_decile_lgbm
```

## Automation (GitHub Actions)

| Workflow | When | What |
|---|---|---|
| `daily-paper-trade` | Mon-Fri 21:35 UTC | updates every account in `paper/ACTIVE`, commits ledgers and reports |
| `broker-paper-sync` | Mon-Fri 13:00 UTC | mirrors `v1_decile_lgbm` into an **Alpaca paper** account; inactive until you add API-key secrets |
| `release-executables` | on tag `v*` | builds Windows/macOS/Linux apps and attaches them to a Release |
| `backtest` | manual | regenerates backtest reports |
| `tests` | every push | unit, causality (no look-ahead), golden-master and broker-safety tests |

## How to judge whether a strategy "really works"

1. Wait **at least 6 months** (ideally 12) of paper trading. Short windows are noise.
2. Compare against SPY, QQQ and 60/40 on Sharpe, max drawdown and Calmar, *and* against the
   baselines. A model that doesn't beat `base_momentum_12_1` isn't adding value.
3. Check that live results are in the same ballpark as the backtest.
4. Then broker paper trading, then small live size. See [docs/BROKERS.md](docs/BROKERS.md).

*Research software, not investment advice.*
