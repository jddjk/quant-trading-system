# Quant Trading System: regime-adaptive decile forecasts (paper trading)

An implementation of the *Quantitative Trading System Plan v3.0*, re-scoped into a
testable MVP (see **[docs/PLAN_REVIEW.md](docs/PLAN_REVIEW.md)** for the critique and every
change made to the plan).

**No real money is involved.** The system trades a simulated $100,000 account against real
market data, every US trading day, and publishes its own track record.

| Where to look | What it shows |
|---|---|
| **[paper/REPORT.md](paper/REPORT.md)** | **Live forward paper-trading record** vs SPY / QQQ / 60-40 / equal-weight universe. Updated automatically after each US close. |
| [reports/BACKTEST.md](reports/BACKTEST.md) | Walk-forward backtest 2016 to now (biased upward; see the caveats) |
| [docs/PLAN_REVIEW.md](docs/PLAN_REVIEW.md) | Analysis of the original plan, the math fixes, the revised roadmap |
| `paper/ledger.csv`, `paper/trades.csv`, `paper/decisions.jsonl` | Every daily NAV, every simulated fill, every decision with its reasons |

## How it works

```
Yahoo (daily OHLCV, dividends, splits, VIX/VIX3M) + FRED (curve, 10y)
  -> 45 causal features (daily + in-progress-week resolutions, rank-normalised)
  -> LightGBM 10-decile classifier (purged + embargoed walk-forward)
  -> expected return, true CVaR(20%), right-tail convexity G, growth boost Psi
  -> regime engine: Bull / Transition / Shock (VIX term structure, trend, credit,
     BOCPD changepoints, Mahalanobis + sliced-Wasserstein shift) with hysteresis
  -> convex optimizer (cvxpy): alpha - risk - CVaR - costs, regime equity band,
     bond sleeve SHY/IEF/TLT/LQD, cash
  -> event engine: decide at close, fill at next open, spread + sqrt impact,
     dividends (DRIP / dry-powder by regime), splits, hard-stop watchdog
```

The **same `Engine` class** runs the backtest and the live paper account, so the two are
directly comparable.

| Plan component | Module |
|---|---|
| BaseDataProvider plugins (Stage 1) | `qts/data/` |
| Multi-timeframe features, alignment score A | `qts/features/` |
| Purged / embargoed walk-forward + CPCV | `qts/validation.py` |
| 10-decile distributional head | `qts/model/decile.py` |
| ACI interval calibration (Tier-3 fast params) | `qts/model/aci.py` |
| BOCPD, distribution shift, regime bands, bond hedge | `qts/regime/` |
| mu, CVaR, G, Psi, dynamic caps, vol-drag | `qts/portfolio/scoring.py` |
| Convex optimizer, cost model | `qts/portfolio/optimizer.py`, `costs.py` |
| Event-driven engine, DRIP, watchdog | `qts/engine.py` |
| Forward paper trading + reporting | `qts/paper/runner.py` |

## Running locally

```bash
pip install -r requirements.txt
```

```bash
python -m pytest -q tests
```

```bash
python -m qts backtest --start 2016-01-04
```

```bash
python -m qts paper run
```

```bash
python -m qts regime
```

## Automation (GitHub Actions)

* `daily-paper-trade`: runs Mon-Fri at 21:35 UTC (after the New York close). It
  processes the day, fills yesterday's orders at today's open, marks to market, decides new
  orders, and commits `paper/` and `models/`. You can also trigger it manually from the
  **Actions** tab ("Run workflow").
* `backtest`: manual; regenerates `reports/`.
* `tests`: runs on every push.

The repository needs **Settings -> Actions -> General -> Workflow permissions -> "Read and
write permissions"** so the bot can commit the ledger.

## How to judge whether it "really works"

1. Wait **at least 6 months** (ideally 12) of paper trading. Short windows are noise.
2. Compare against **SPY, QQQ, 60/40 and the equal-weight universe** on Sharpe, max
   drawdown and Calmar (all in `paper/REPORT.md`).
3. Check that live results are in the same ballpark as the backtest. Large under-performance
   suggests over-fitting or hindsight bias in the backtest.
4. Only then consider a broker paper account (Alpaca), then micro-lots of real money.

*This is research software, not investment advice.*
