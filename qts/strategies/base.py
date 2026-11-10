"""Strategy plug-in interface.

A Strategy turns market information available at the close of `date` into
target portfolio weights. The Engine owns the account (cash, shares, fills,
dividends, watchdog); the Strategy owns its models and its own state.

Every strategy has an immutable `name` and a `fingerprint` (hash of its
configuration + STRATEGY_API). A paper account remembers the fingerprint it
was started with and refuses to run if the definition changes, so an existing
track record is never silently altered: create a new name instead.
"""
from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import asdict, fields, is_dataclass
from pathlib import Path

import pandas as pd

from ..config import CFG
from ..regime.engine import bond_choice

STRATEGY_API = 1          # serialized into fingerprints; never change
CURRENT_API_LEVEL = 4     # parameter-schema generation; strategies record the level they were created at


def _fingerprint_view(obj, level: int):
    """asdict() that drops fields added after API `level` (metadata 'since') while they hold their neutral
    default, recursively, so adding options never re-fingerprints strategies created earlier."""
    out = {}
    for f in fields(obj):
        v = getattr(obj, f.name)
        if f.metadata.get("since", 0) > level and v == f.default:
            continue
        out[f.name] = _fingerprint_view(v, level) if is_dataclass(v) else v
    return out


class Strategy(ABC):
    name: str = "abstract"
    description: str = ""
    uses_model: bool = False
    created_api: int = CURRENT_API_LEVEL

    def __init__(self, name: str | None = None, params=None, description: str = ""):
        if name:
            self.name = name
        if description:
            self.description = description
        self.params = params
        self.ctx = None
        self.mode = "walkforward"
        self.model_dir: Path | None = None
        self.first_test_pos: int | None = None
        self.pred_log: list[pd.DataFrame] = []

    # ---- identity
    def config(self) -> dict:
        """Everything that can change this strategy's decisions: its own params AND the shared
        engine configuration (costs, regime bands, model hyper-parameters, universe)."""
        from ..universe import THEMES
        p = _fingerprint_view(self.params, self.created_api) if is_dataclass(self.params) else (self.params or {})
        cfg = asdict(CFG)
        cfg["lgbm_params"] = {k: v for k, v in cfg["lgbm_params"].items() if k != "num_threads"}  # speed only
        return {"class": type(self).__name__, "params": p, "api": STRATEGY_API, "engine": cfg,
                "universe": THEMES}

    def fingerprint(self) -> str:
        blob = json.dumps(self.config(), sort_keys=True, default=str).encode()
        return hashlib.sha256(blob).hexdigest()[:16]

    # ---- lifecycle
    def bind(self, ctx, mode: str, first_test_pos: int | None = None, model_dir: Path | None = None,
             state: dict | None = None):
        """mode: 'walkforward' (backtest, retrain on schedule) or 'paper' (persisted model)."""
        self.ctx, self.mode, self.first_test_pos, self.model_dir = ctx, mode, first_test_pos, model_dir
        self.load_state(state or {})
        self.prepare(ctx)
        return self

    def prepare(self, ctx):
        """Pre-compute anything strategy-specific (called once per run)."""

    def load_state(self, state: dict):
        pass

    def state(self) -> dict:
        return {}

    def on_day(self, date, pos: int):
        """Called every trading day after mark-to-market (e.g. calibration updates)."""

    @abstractmethod
    def decide(self, date, nav: float, investable: float, w_now: pd.Series, reason: str) -> dict:
        """Return info dict with at least {'targets': {ticker: weight of investable NAV}}."""

    # ---- shared helpers
    def regime_row(self, date):
        return self.ctx.regime.loc[date]

    def band(self, date):
        return CFG.regime_bands[self.regime_row(date).regime]

    def bond_sleeve(self, date, weight: float) -> dict[str, float]:
        return {b: weight * w for b, w in bond_choice(self.regime_row(date)).items()}
