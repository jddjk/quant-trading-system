# Strategies: adding, changing and comparing

## The rules

1. **A strategy name is permanent.** `v1_decile_lgbm` will always mean exactly the same logic.
2. **Never edit a running strategy; add a new one.** Every paper account stores the strategy's
   *fingerprint* (hash of its configuration). If the definition changes, the daily run stops
   with an error instead of silently altering the track record.
3. **Shared code is protected by golden tests** (`tests/test_regression.py`). If a change to
   features/optimizer/engine would alter a frozen strategy's results, CI fails.
4. Every strategy gets its **own paper account** (`paper/<name>/`) and appears on
   `paper/LEADERBOARD.md`. Which ones run daily is controlled by `paper/ACTIVE`.

## Built-in strategies

| Name | What it is | Why it exists |
|---|---|---|
| `v1_decile_lgbm` | LightGBM 10-decile on raw excess returns, Ledoit-Wolf, ACI, beta cap, regime bands | The original MVP |
| `v2_residual_robust` | IPCA residual target, Gerber+RMT covariance, Wasserstein-DRO, Conformal PID | Feasible v4-plan upgrades |
| `base_momentum_12_1` | 12-1 momentum top-20, same regime bands | Is the ML model better than classic momentum? |
| `base_regime_qqq` | QQQ + the regime engine's equity/bond/cash | Is the regime engine worth anything on its own? |

## Option A: a variant without code (JSON)

Create `strategies/<name>.json` (copy from `examples/strategies/`):

```json
{
  "name": "v2b_no_dro",
  "base": "decile",
  "description": "v2 without the Wasserstein-DRO penalty",
  "params": {"target": "ipca_residual", "covariance": "gerber_rmt",
             "calibrator": "conformal_pid", "wdro_eps": 0.0}
}
```

Available `base` values and their parameters:

* `decile`: `target` (`raw` | `ipca_residual`), `covariance` (`ledoit_wolf` | `gerber_rmt`),
  `calibrator` (`aci` | `conformal_pid`), `wdro_eps`, `wdro_kappa`, `beta_cap`, `smoothing`,
  `use_regime`, `retrain_every`, `paper_retrain_days`
* `momentum`: `n_names`, `use_regime`
* `regime_fund`: `fund` (`SPY` | `QQQ`)

## Option B: new logic (Python plug-in)

Create `plugins/<anything>.py` (see `examples/plugins/low_vol.py`):

```python
from dataclasses import dataclass
from qts.strategies.base import Strategy
from qts.strategies.registry import register

@dataclass(frozen=True)
class P:
    n: int = 25

class LowVol(Strategy):
    def prepare(self, ctx):
        self.vol = ctx.md.stocks.close.pct_change().rolling(60).std()
    def decide(self, date, nav, investable, w_now, reason):
        band = self.band(date)                       # regime equity/bond/cash band
        pick = self.vol.loc[date].dropna().nsmallest(self.params.n).index
        targets = {t: band.equity / len(pick) for t in pick}
        targets.update(self.bond_sleeve(date, band.bond))
        return {"targets": targets, "reason": reason, "date": str(date.date())}

register(lambda: LowVol("low_vol_25", P(), "25 lowest-volatility stocks"), "low_vol_25")
```

Everything available to a strategy is on `self.ctx` (prices, 45 features `ctx.X`, labels `ctx.y`,
regime signals `ctx.regime`, betas, dollar volume). Targets are weights of investable NAV;
whatever is not allocated stays in cash.

### Swapping only the model

To try a different learner (PyTorch, XGBoost, a foundation model...), implement the same interface
as `qts/model/decile.py::DecileModel` (`fit(X, y)`, `predict_proba(X)`, `zbar`, `edges`, `save/load`)
and subclass `DecileStrategy` overriding `train()`. Register it under a new name; v1 is untouched.

## Workflow for a new idea

```bash
python -m qts strategies
```

```bash
python -m qts compare --strategies v1_decile_lgbm,my_new_idea --start 2016-01-04
```

If it looks promising, add its name to `paper/ACTIVE` and commit. The daily job starts its paper
account at the next close. Judge it on the paper record, not the backtest.
