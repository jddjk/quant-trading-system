"""Decile-distribution strategy family (v1 and its variants).

All behaviour switches live in `DecileParams`; v1 is the all-defaults instance
and reproduces the original engine bit-for-bit (see tests/test_regression.py).
"""
from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

from ..config import CFG
from ..model.calibration import CALIBRATORS
from ..model.decile import DecileModel
from ..model.ipca import IPCA
from ..portfolio.costs import linear_cost_rate
from ..portfolio.covariance import COVARIANCE
from ..portfolio.optimizer import optimize_equity
from ..portfolio.scoring import score
from ..regime.engine import CHI2_99_DOF6
from ..validation import walk_forward_schedule
from .base import Strategy


@dataclass(frozen=True)
class DecileParams:
    target: str = "raw"               # "raw" | "ipca_residual"
    covariance: str = "ledoit_wolf"   # "ledoit_wolf" | "gerber_rmt"
    calibrator: str = "aci"           # "aci" | "conformal_pid"
    wdro_eps: float = 0.0             # Wasserstein-DRO base radius (0 = off)
    wdro_kappa: float = 1.0           # radius growth per unit of shift above threshold
    beta_cap: bool = True
    smoothing: bool = True            # average last horizon/rebalance forecasts
    use_regime: bool = True           # False -> always use the bull band
    retrain_every: int = CFG.retrain_every
    paper_retrain_days: int = 21
    # ---- added in API 2 (excluded from fingerprints while at their neutral default) ----
    risk_scale: float = field(default=1.0, metadata={"since": 2})   # multiplies lambda_cov and lambda_tail
    universe: str = field(default="all", metadata={"since": 2})     # "all" | "pre2015" (hindsight-bias check)


class TrainedModel:
    def __init__(self, decile: DecileModel, ipca: IPCA | None = None):
        self.decile, self.ipca = decile, ipca

    def save(self, path):
        self.decile.save(path)
        if self.ipca is not None:
            (path / "ipca.json").write_text(json.dumps(self.ipca.to_dict()))

    @classmethod
    def load(cls, path):
        ip = IPCA.from_dict(json.loads((path / "ipca.json").read_text())) if (path / "ipca.json").exists() else None
        return cls(DecileModel.load(path), ip)


# In-process memo of walk-forward fits: variants that share a target reuse the same trained models
# (models depend only on data, target and training window, not on portfolio settings).
_MODEL_MEMO: dict = {}


class DecileStrategy(Strategy):
    uses_model = True
    SMOOTH_COLS = ("mu", "cvar", "G", "alpha", "p_top")

    def __init__(self, name: str, params: DecileParams, description: str = ""):
        super().__init__(name, params, description)
        self.p: DecileParams = params
        self._wf_cache: dict = {}
        self._paper_model: TrainedModel | None = None

    # ---------------------------------------------------------------- state
    def load_state(self, st: dict):
        cal_cls = CALIBRATORS[self.p.calibrator]
        self.cal = cal_cls(**st["calibrator"]) if "calibrator" in st else cal_cls()
        self.open_preds: list = st.get("open_preds", [])
        self.score_hist: list = st.get("score_hist", [])
        self.model_meta: dict = st.get("model_meta", {})

    def state(self) -> dict:
        return dict(calibrator=self.cal.to_dict(), open_preds=self.open_preds,
                    score_hist=self.score_hist, model_meta=self.model_meta)

    # ---------------------------------------------------------------- training
    def _labels(self, X: pd.DataFrame, ipca: IPCA | None) -> pd.DataFrame:
        y = self.ctx.y
        if ipca is None:
            return y
        eps = ipca.residuals(X, y["fwd"])
        vol = self.ctx.vol20.stack().rename("v").rename_axis(["date", "ticker"])
        d = eps.rename("eps").rename_axis(["date", "ticker"]).to_frame().join(vol, how="inner")
        z = d["eps"] / (d["v"] * np.sqrt(CFG.horizon))
        r = z.groupby(level=0).rank(pct=True)
        dec = np.floor(r * CFG.n_deciles).clip(upper=CFG.n_deciles - 1)
        return pd.DataFrame({"z": z, "decile": dec}).dropna()

    def train(self, train_end_pos: int, stride: int = 5) -> TrainedModel:
        ctx = self.ctx
        end = ctx.dates[train_end_pos]
        d = ctx.X.index.get_level_values(0)
        keep = ctx.dates[:train_end_pos + 1][::-1][::stride]
        Xtr = ctx.X[(d <= end) & d.isin(keep)]
        ipca = None
        if self.p.target == "ipca_residual":
            ipca = IPCA().fit(Xtr, ctx.y["fwd"])
        y = self._labels(Xtr, ipca)
        return TrainedModel(DecileModel().fit(Xtr, y), ipca)

    def model_for(self, date) -> TrainedModel | None:
        ctx = self.ctx
        pos = ctx.pos[date]
        if self.mode == "walkforward":
            cur = None
            for train_end, ts, _ in walk_forward_schedule(ctx.dates, self.first_test_pos, self.p.retrain_every,
                                                          CFG.horizon, CFG.embargo):
                if ts <= date:
                    cur = (train_end, ts)
            if cur is None:
                return None
            if cur not in self._wf_cache:
                key = (ctx.__dict__.setdefault("_token", uuid.uuid4().hex), self.p.target, ctx.pos[cur[0]])
                self._wf_cache.clear()
                if key not in _MODEL_MEMO:
                    t0 = time.time()
                    _MODEL_MEMO[key] = self.train(ctx.pos[cur[0]])
                    print(f"  [{self.name}] trained through {cur[0].date()} for test from {cur[1].date()} "
                          f"({time.time()-t0:.0f}s)")
                self._wf_cache[cur] = _MODEL_MEMO[key]
            return self._wf_cache[cur]
        # paper mode: persisted model, retrained every `paper_retrain_days`
        if self._paper_model is None and self.model_dir and (self.model_dir / "booster.txt").exists():
            self._paper_model = TrainedModel.load(self.model_dir)
        last = self.model_meta.get("fit_date")
        last_ts = pd.Timestamp(last) if last else None
        stale = (self._paper_model is None or last_ts is None or last_ts not in ctx.pos
                 or pos - ctx.pos[last_ts] >= self.p.paper_retrain_days)
        if stale:
            train_end = pos - CFG.horizon - 1 - CFG.embargo
            print(f"  [{self.name}] retraining model through {ctx.dates[train_end].date()}")
            self._paper_model = self.train(train_end)
            if self.model_dir:
                self.model_dir.mkdir(parents=True, exist_ok=True)
                self._paper_model.save(self.model_dir)
            self.model_meta = {"fit_date": str(date.date()), "train_end": self._paper_model.decile.train_end}
        return self._paper_model

    # ---------------------------------------------------------------- calibration
    def _realised_z(self, d, tickers, model: TrainedModel | None):
        try:
            yd = self.ctx.y.loc[d]
        except KeyError:
            return None
        if self.p.target == "ipca_residual" and model is not None and model.ipca is not None:
            Xd = self.ctx.X.loc[[d]]
            eps = model.ipca.residuals(Xd, self.ctx.y["fwd"].loc[[d]])
            if eps.empty:
                return None
            z = eps.droplevel(0) / (self.ctx.vol20.loc[d] * np.sqrt(CFG.horizon))
            return z.reindex(tickers)
        return yd["z"].reindex(tickers)

    def on_day(self, date, pos: int):
        if not self.open_preds:
            return
        remaining = []
        model = self._current_model_for_calibration()
        for rec in self.open_preds:
            if rec["pos"] + CFG.horizon + 1 > pos:
                remaining.append(rec)
                continue
            z = self._realised_z(self.ctx.dates[rec["pos"]], rec["tickers"], model)
            if z is None:
                continue
            ok = z.notna().values
            if ok.sum() < 5:
                continue
            miss = self.cal.miss_rate(np.array(rec["P"])[ok], np.array(rec["edges"]), z.values[ok])
            self.cal.update(miss, int(ok.sum()))
        self.open_preds = remaining

    def _current_model_for_calibration(self):
        if self.mode == "walkforward":
            return next(iter(self._wf_cache.values()), None)
        return self._paper_model

    # ---------------------------------------------------------------- decision
    def _smooth(self, sc: pd.DataFrame) -> pd.DataFrame:
        k = max(1, CFG.horizon // CFG.rebalance_every)
        self.score_hist.append({c: sc[c].round(6).to_dict() for c in self.SMOOTH_COLS})
        self.score_hist = self.score_hist[-k:]
        out = sc.copy()
        for c in self.SMOOTH_COLS:
            hist = pd.DataFrame([h[c] for h in self.score_hist]).reindex(columns=sc.index)
            out[c] = hist.mean(axis=0, skipna=True).fillna(sc[c])
        return out

    def select_equity(self, date, nav, w_now, band, budget, regime, risk_mult, info) -> pd.Series | None:
        """Model -> scores -> convex optimizer. Returns equity weights summing to `budget` (None if no model)."""
        ctx = self.ctx
        r = self.regime_row(date)
        model = self.model_for(date)
        try:
            Xt = ctx.X.loc[date]
        except KeyError:
            Xt = pd.DataFrame()
        if self.p.universe == "pre2015" and len(Xt):
            first = ctx.md.stocks.close.apply(lambda c: c.first_valid_index())
            Xt = Xt[Xt.index.isin(first[first < pd.Timestamp("2015-01-01")].index)]
        if model is None or not len(Xt):
            return None
        dm = model.decile
        P = dm.predict_proba(Xt)
        sig_h = ctx.vol20.loc[date] * np.sqrt(CFG.horizon)
        shift_flag = bool(np.isfinite(r.maha) and r.maha > CHI2_99_DOF6)
        sc = score(P, dm.zbar, sig_h, ctx.align.loc[date], band, shift_flag)
        if self.p.smoothing:
            sc = self._smooth(sc)
        stock_cols = list(ctx.md.stocks.close.columns)
        cost_rate = pd.Series(linear_cost_rate(nav, ctx.adv.loc[date].reindex(sc.index).values,
                                               ctx.vol20.loc[date].reindex(sc.index).values), index=sc.index)
        eps = 0.0
        if self.p.wdro_eps > 0:
            shift = (r.maha / CHI2_99_DOF6) if np.isfinite(r.maha) else 0.0
            eps = self.p.wdro_eps * (1 + self.p.wdro_kappa * max(0.0, shift - 1.0))
        w_eq = optimize_equity(sc, ctx.rets.loc[:date, stock_cols], w_now.reindex(sc.index).dropna(),
                               budget, band, cost_rate, risk_mult,
                               beta=ctx.beta.loc[date] if self.p.beta_cap else None,
                               beta_cap=CFG.beta_cap[regime] if self.p.beta_cap else None,
                               cov_fn=COVARIANCE[self.p.covariance], wdro_eps=eps)
        self.open_preds.append(dict(pos=ctx.pos[date], tickers=list(P.index), P=P.values.round(5).tolist(),
                                    edges=list(map(float, dm.edges))))
        out = sc.copy()
        out["date"] = date
        self.pred_log.append(out[["date", "mu", "cvar", "G", "alpha"]])
        info["top"] = sc.sort_values("alpha", ascending=False).head(10)[["mu", "cvar", "G", "alpha", "p_top"]].round(4)
        info["wdro_eps"] = eps
        return w_eq

    def decide(self, date, nav, investable, w_now, reason):
        r = self.regime_row(date)
        regime = r.regime if self.p.use_regime else "bull"
        band = CFG.regime_bands[regime]
        if self.p.risk_scale != 1.0:
            band = replace(band, lambda_cov=band.lambda_cov * self.p.risk_scale,
                           lambda_tail=band.lambda_tail * self.p.risk_scale)
        risk_mult = self.cal.risk_multiplier()
        E = band.equity * (1 - 0.25 * (risk_mult - 1))
        targets: dict[str, float] = {}
        info = dict(date=str(date.date()), regime=regime, why=r.why, risk_mult=risk_mult,
                    calib=round(getattr(self.cal, "alpha", 0.0), 4), reason=reason, equity_budget=E)
        w_eq = self.select_equity(date, nav, w_now, band, E, regime, risk_mult, info)
        if w_eq is not None:
            targets.update(w_eq.to_dict())
        for b, w in self.bond_sleeve(date, band.bond).items():
            targets[b] = targets.get(b, 0.0) + w
        info["targets"] = targets
        return info
