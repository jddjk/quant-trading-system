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
    features: str = field(default="base", metadata={"since": 3})    # "base" | "base+v5" (reversal, lead-lag, Levy)
    model_kind: str = field(default="lgbm", metadata={"since": 3})  # "lgbm" | "deep" | "deep_ens" (online-IC blend)
    # ---- added in API 4 ----
    fee_bps: float = field(default=0.0, metadata={"since": 4})      # broker commission per trade, seen by the optimizer


class TrainedModel:
    def __init__(self, decile: DecileModel, ipca: IPCA | None = None, deep=None):
        self.decile, self.ipca, self.deep = decile, ipca, deep
        self._deep_path = None

    def save(self, path):
        self.decile.save(path)
        if self.ipca is not None:
            (path / "ipca.json").write_text(json.dumps(self.ipca.to_dict()))
        if self.deep is not None:
            self.deep.save(path)

    @classmethod
    def load(cls, path):
        ip = IPCA.from_dict(json.loads((path / "ipca.json").read_text())) if (path / "ipca.json").exists() else None
        m = cls(DecileModel.load(path), ip)
        if (path / "deep.msgpack").exists():
            m._deep_path = path          # loaded lazily (needs the data tensors for shapes)
        return m


# deep-model fit chain per (context, features): incremental fine-tuning needs the previous fit;
# _DEEP_MEMO shares each fit between strategies that use the same features and training window
_DEEP_CHAIN: dict = {}
_DEEP_MEMO: dict = {}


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
        self.ens_preds: list = st.get("ens_preds", [])
        self.ic_hist: dict = st.get("ic_hist", {"deep": [], "lgbm": []})

    def state(self) -> dict:
        d = dict(calibrator=self.cal.to_dict(), open_preds=self.open_preds,
                 score_hist=self.score_hist, model_meta=self.model_meta)
        if self.p.model_kind != "lgbm":
            d.update(ens_preds=self.ens_preds, ic_hist={k: v[-60:] for k, v in self.ic_hist.items()})
        return d

    # ---------------------------------------------------------------- features
    def X(self) -> pd.DataFrame:
        ctx = self.ctx
        if self.p.features == "base":
            return ctx.X
        if "_X_v5" not in ctx.__dict__:
            from ..features.v5 import v5_features
            ctx.__dict__["_X_v5"] = ctx.X.join(v5_features(ctx.md, ctx.X.index))
        return ctx.__dict__["_X_v5"]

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
        X = self.X()
        d = X.index.get_level_values(0)
        keep = ctx.dates[:train_end_pos + 1][::-1][::stride]
        Xtr = X[(d <= end) & d.isin(keep)]
        ipca = None
        if self.p.target == "ipca_residual":
            ipca = IPCA().fit(Xtr, ctx.y["fwd"])
        y = self._labels(Xtr, ipca)
        tm = TrainedModel(DecileModel().fit(Xtr, y), ipca)
        if self.p.model_kind != "lgbm":
            tm.deep = self._train_deep(train_end_pos)
        return tm

    # ---------------------------------------------------------------- deep model
    def deep_data(self):
        from ..model.deep import DeepData, label_matrix
        k = f"_deep_{self.p.features}"
        if k not in self.ctx.__dict__:
            dd = DeepData(self.X(), self.ctx.regime, self.ctx.dates)
            self.ctx.__dict__[k] = (dd, label_matrix(dd, self.ctx.y))
        return self.ctx.__dict__[k]

    def _train_deep(self, train_end_pos: int):
        from ..model.deep import DeepDecileModel
        if self.p.target != "raw":
            raise ValueError("deep models support target='raw' only")
        dd, Y = self.deep_data()
        ck = (self.ctx.__dict__.setdefault("_token", uuid.uuid4().hex), self.p.features)
        if (ck, train_end_pos) in _DEEP_MEMO:
            m, since = _DEEP_MEMO[(ck, train_end_pos)]
            self.model_meta["deep_since_full"] = since
            return m
        prev = _DEEP_CHAIN.get(ck)
        if prev is None and self.mode == "paper" and getattr(self, "_paper_model", None) is not None \
                and self._paper_model._deep_path is not None:
            prev = (DeepDecileModel.load(self._paper_model._deep_path, dd), self.model_meta.get("deep_since_full", 0))
        t0 = time.time()
        if prev is None or prev[1] >= 3:           # full refit every 4th retrain
            m = DeepDecileModel().fit(dd, Y, train_end_pos, epochs=4)
            since = 0
        else:                                       # incremental: warm start, recent 252d + replay, low lr
            m = DeepDecileModel(prev[0].seed)
            m.n_fits = prev[0].n_fits
            m.fit(dd, Y, train_end_pos, recent_only=252, epochs=3, lr=3e-4, init=prev[0].params)
            since = prev[1] + 1
        _DEEP_CHAIN[ck] = (m, since)
        _DEEP_MEMO[(ck, train_end_pos)] = (m, since)
        self.model_meta["deep_since_full"] = since
        print(f"  [{self.name}] deep model {'refit' if since == 0 else 'fine-tuned'} ({time.time()-t0:.0f}s)")
        return m

    def ens_weight(self) -> float:
        if self.p.model_kind == "deep":
            return 1.0
        a, b = self.ic_hist.get("deep", [])[-26:], self.ic_hist.get("lgbm", [])[-26:]
        if len(a) < 8:
            return 0.5
        return float(np.clip(1 / (1 + np.exp(-25 * (np.mean(a) - np.mean(b)))), 0.2, 0.8))

    def predict_P(self, model: TrainedModel, date, Xt: pd.DataFrame) -> pd.DataFrame:
        P = model.decile.predict_proba(Xt)
        if self.p.model_kind == "lgbm":
            return P
        dd, _ = self.deep_data()
        if model.deep is None and model._deep_path is not None:
            from ..model.deep import DeepDecileModel
            model.deep = DeepDecileModel.load(model._deep_path, dd)
        if model.deep is None or date not in dd.pos:
            return P
        probs = model.deep.predict_day(dd, dd.pos[date])
        Pd = pd.DataFrame(probs, index=dd.tickers, columns=P.columns).reindex(P.index).fillna(0.1)
        w = self.ens_weight()
        z = model.decile.zbar
        self.ens_preds.append(dict(pos=self.ctx.pos[date], tickers=list(P.index),
                                   mu_deep=(Pd.values @ z).round(5).tolist(), mu_lgbm=(P.values @ z).round(5).tolist()))
        return w * Pd + (1 - w) * P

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
                key = (ctx.__dict__.setdefault("_token", uuid.uuid4().hex), self.p.target, self.p.features,
                       self.p.model_kind, ctx.pos[cur[0]])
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
            self.model_meta.update({"fit_date": str(date.date()), "train_end": self._paper_model.decile.train_end})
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

    def _update_ensemble(self, pos: int):
        keep = []
        for rec in self.ens_preds:
            if rec["pos"] + CFG.horizon + 1 > pos:
                keep.append(rec)
                continue
            try:
                z = self.ctx.y.loc[self.ctx.dates[rec["pos"]]]["z"].reindex(rec["tickers"])
            except KeyError:
                continue
            ok = z.notna().values
            if ok.sum() < 10:
                continue
            zr = pd.Series(z.values[ok]).rank()
            for k in ("deep", "lgbm"):
                mu = pd.Series(np.array(rec[f"mu_{k}"])[ok]).rank()
                self.ic_hist.setdefault(k, []).append(float(np.corrcoef(mu, zr)[0, 1]))
        self.ens_preds = keep

    def on_day(self, date, pos: int):
        if self.p.model_kind != "lgbm" and self.ens_preds:
            self._update_ensemble(pos)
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
            Xt = self.X().loc[date]
        except KeyError:
            Xt = pd.DataFrame()
        if self.p.universe == "pre2015" and len(Xt):
            first = ctx.md.stocks.close.apply(lambda c: c.first_valid_index())
            Xt = Xt[Xt.index.isin(first[first < pd.Timestamp("2015-01-01")].index)]
        if model is None or not len(Xt):
            return None
        dm = model.decile
        P = self.predict_P(model, date, Xt)
        sig_h = ctx.vol20.loc[date] * np.sqrt(CFG.horizon)
        shift_flag = bool(np.isfinite(r.maha) and r.maha > CHI2_99_DOF6)
        sc = score(P, dm.zbar, sig_h, ctx.align.loc[date], band, shift_flag)
        if self.p.smoothing:
            sc = self._smooth(sc)
        sc = self.adjust_scores(date, sc, info)
        stock_cols = list(ctx.md.stocks.close.columns)
        cost_rate = pd.Series(linear_cost_rate(nav, ctx.adv.loc[date].reindex(sc.index).values,
                                               ctx.vol20.loc[date].reindex(sc.index).values), index=sc.index)
        if self.p.fee_bps:
            cost_rate = cost_rate + self.p.fee_bps * 1e-4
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
        info["ranking"] = self._ranking(sc, P, Xt, w_eq, budget)       # explanation only; no effect on trading
        return w_eq

    def adjust_scores(self, date, sc: pd.DataFrame, info: dict) -> pd.DataFrame:
        """Hook for overlays (sector flow, news) applied to the scores before optimisation. Default: none."""
        return sc

    FEATURE_LABELS = {
        "mom12_1": "12-1 month momentum", "ret126": "6-month return", "ret63": "3-month return",
        "ret21": "1-month return", "ret5": "1-week return", "hi52_prox": "closeness to 52-week high",
        "align_A": "multi-timeframe trend alignment", "rsi14": "RSI(14)", "rvol": "relative volume",
        "rvol5": "5-day relative volume", "vol20": "20-day volatility", "beta": "beta to S&P 500",
        "rs_qqq63": "3-month strength vs QQQ", "rs_group63": "3-month strength vs its theme",
        "group_mom63": "theme momentum", "obv_slope": "on-balance-volume trend", "cmf": "money flow (CMF)",
        "mfi": "money flow index", "macd_hist": "MACD histogram", "adx": "trend strength (ADX)",
        "bb_pctb": "position in Bollinger band", "squeeze": "volatility squeeze", "dollar_vol": "dollar volume",
        "ema200_dist": "distance above 200-day EMA", "ema50_dist": "distance above 50-day EMA",
        "w_ema30_dist": "distance above 30-week EMA", "var_ratio": "trend persistence (variance ratio)",
    }

    def _ranking(self, sc, P, Xt, w_eq, budget) -> pd.DataFrame:
        r = sc[["mu", "cvar", "G", "alpha", "p_top", "sigma_h"]].copy()
        r["p_top"] = P[["p9", "p10"]].sum(axis=1).reindex(r.index)
        r["p_bottom"] = P[["p1", "p2"]].sum(axis=1).reindex(r.index)
        r["rank"] = r["alpha"].rank(ascending=False, method="first").astype(int)
        r["weight_unit"] = (w_eq / budget).reindex(r.index).fillna(0.0) if budget > 0 else 0.0
        stock_cols = [c for c in Xt.columns if c in self.FEATURE_LABELS]

        def standouts(t):
            if t not in Xt.index:
                return ""
            x = Xt.loc[t, stock_cols].astype(float).dropna()
            top = x.reindex(x.abs().sort_values(ascending=False).index).head(3)
            return "; ".join(f"{self.FEATURE_LABELS[k]} {'high' if v > 0 else 'low'} ({v:+.2f})" for k, v in top.items())
        r["signals"] = [standouts(t) for t in r.index]
        for c in ("flow", "news", "news_n", "news_headline"):     # overlay explanations, when a strategy adds them
            if c in sc:
                r[c] = sc[c].reindex(r.index)
        return r.sort_values("rank").round(5)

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
