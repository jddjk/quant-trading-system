"""Shift-robust deep decile model (JAX/Flax), compatible with DecileModel outputs.

Architecture (one forward pass = one trading day, all stocks):
  stock window x[i, t-L+1..t, F]  --RevIN-->  [x, (x - mean_L)/std_L]          (Kim et al. 2022, RevIN)
  -> linear embed + learned positions -> 1-layer temporal Transformer -> last token h_i
  -> market-guided FiLM:  h_i * (1 + gamma(m_t)) + beta(m_t)                  (MASTER, Li et al. AAAI 2024)
  -> inter-stock multi-head attention across the day's cross-section (masked) (MASTER inter-stock)
  -> 10-way decile logits (cross-entropy with label smoothing)
Distribution-shift handling in training:
  * time-ordered validation tail for early stopping (purged from the label horizon)
  * incremental adaptation: warm-start from the previous fit and fine-tune on recent data + replay of
    older data (DoubleAdapt-style incremental learning, Zhao et al. KDD 2023), full refit periodically
Online ensembling with LightGBM by recent realised IC lives in the strategy (qts/strategies/decile.py).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

L_WINDOW = 20


def _jax():
    os.environ.setdefault("XLA_FLAGS", "--xla_cpu_multi_thread_eigen=true")
    import flax.linen as nn
    import jax
    import jax.numpy as jnp
    import optax
    return jax, jnp, nn, optax


# ----------------------------------------------------------------------------- tensors
class DeepData:
    """Dense [T, N, F] tensors built once per Context."""

    def __init__(self, X: pd.DataFrame, regime: pd.DataFrame, dates: pd.DatetimeIndex):
        mkt_cols = [c for c in X.columns if c.startswith("mkt_")]
        stock_cols = [c for c in X.columns if not c.startswith("mkt_")]
        self.tickers = sorted(X.index.get_level_values(1).unique())
        self.dates = dates
        T, N = len(dates), len(self.tickers)
        di = pd.Index(dates).get_indexer(X.index.get_level_values(0))
        ti = pd.Index(self.tickers).get_indexer(X.index.get_level_values(1))
        xs = np.zeros((T, N, len(stock_cols)), np.float32)
        xs[di, ti] = np.nan_to_num(X[stock_cols].values.astype(np.float32))
        self.valid = np.zeros((T, N), bool)
        self.valid[di, ti] = True
        self.xs = xs
        # market state: context features + regime signals, causal rolling z-score (252d)
        m = X[mkt_cols].groupby(level=0).first().reindex(dates)
        rg = regime.reindex(dates)[["vix", "term", "spy_200", "spy_dd63", "rvol20", "credit21", "cp_prob", "maha"]]
        m = pd.concat([m, rg], axis=1).astype(float)
        z = (m - m.rolling(252, min_periods=60).mean()) / (m.rolling(252, min_periods=60).std() + 1e-6)
        self.mkt = np.nan_to_num(z.clip(-5, 5).values.astype(np.float32))
        self.F, self.M = xs.shape[2], self.mkt.shape[1]
        self.pos = {d: i for i, d in enumerate(dates)}

    def window(self, t: int):
        lo = t - L_WINDOW + 1
        return self.xs[lo:t + 1].transpose(1, 0, 2), self.mkt[t], self.valid[t]   # [N, L, F], [M], [N]


def label_matrix(dd: DeepData, labels: pd.DataFrame) -> np.ndarray:
    Y = np.full((len(dd.dates), len(dd.tickers)), -1, np.int32)
    lab = labels["decile"].dropna()
    di = pd.Index(dd.dates).get_indexer(lab.index.get_level_values(0))
    ti = pd.Index(dd.tickers).get_indexer(lab.index.get_level_values(1))
    ok = (di >= 0) & (ti >= 0)
    Y[di[ok], ti[ok]] = lab.values[ok].astype(np.int32)
    return Y


# ----------------------------------------------------------------------------- network
def build_net(d_model=48, heads=4, dropout=0.1):
    jax, jnp, nn, optax = _jax()

    class TemporalBlock(nn.Module):
        @nn.compact
        def __call__(self, x, train):
            a = nn.MultiHeadDotProductAttention(num_heads=heads, dropout_rate=dropout, deterministic=not train)(x, x)
            x = nn.LayerNorm()(x + a)
            f = nn.Dense(2 * d_model)(x)
            f = nn.Dropout(dropout, deterministic=not train)(nn.gelu(f))
            return nn.LayerNorm()(x + nn.Dense(d_model)(f))

    class Net(nn.Module):
        @nn.compact
        def __call__(self, x, m, mask, train=False):
            # x: [N, L, F]; m: [M]; mask: [N]
            mu = x.mean(axis=1, keepdims=True)
            sd = x.std(axis=1, keepdims=True) + 1e-5
            x = jnp.concatenate([x, (x - mu) / sd], axis=-1)                 # RevIN-style instance norm
            h = nn.Dense(d_model)(x)
            h = h + self.param("pos", nn.initializers.normal(0.02), (x.shape[1], d_model))
            h = TemporalBlock()(h, train)[:, -1, :]                           # [N, d]
            film = nn.Dense(2 * d_model, kernel_init=nn.initializers.zeros)(nn.gelu(nn.Dense(32)(m)))
            g, b = jnp.split(film, 2)
            h = h * (1 + g) + b                                               # market-guided FiLM
            att_mask = (mask[:, None] & mask[None, :])[None]
            a = nn.MultiHeadDotProductAttention(num_heads=heads, dropout_rate=dropout,
                                                deterministic=not train)(h[None], h[None], mask=att_mask)[0]
            h = nn.LayerNorm()(h + a)                                         # inter-stock attention
            h = nn.Dropout(dropout, deterministic=not train)(nn.gelu(nn.Dense(d_model)(h)))
            return nn.Dense(10)(h)

    return Net()


# ----------------------------------------------------------------------------- model
class DeepDecileModel:
    def __init__(self, seed: int = 7):
        self.seed = seed
        self.params = None
        self.n_fits = 0

    def fit(self, dd: DeepData, Y: np.ndarray, train_end_pos: int, start_pos: int = 300, recent_only: int = 0,
            epochs: int = 8, lr: float = 1e-3, init=None, verbose=False):
        jax, jnp, nn, optax = _jax()
        net = build_net()
        rng = np.random.default_rng(self.seed + self.n_fits)
        days = np.arange(max(start_pos, L_WINDOW), train_end_pos + 1)
        days = days[(Y[days] >= 0).sum(1) >= 10]
        if len(days) < 50:
            return self
        n_val = max(20, len(days) // 10)
        tr_days, va_days = days[:-n_val - 21], days[-n_val:]                  # 21-day purge gap
        if recent_only:                                                        # incremental: recent + replay
            recent = tr_days[-recent_only:]
            replay = rng.choice(tr_days[:-recent_only], size=min(len(recent), max(0, len(tr_days) - recent_only)),
                                replace=False) if len(tr_days) > recent_only else np.array([], int)
            tr_days = np.concatenate([recent, replay])
        x0, m0, v0 = dd.window(int(tr_days[0]))
        params = init if init is not None else net.init(jax.random.PRNGKey(self.seed), x0, m0, v0)["params"]
        tx = optax.chain(optax.clip_by_global_norm(1.0), optax.adamw(lr, weight_decay=1e-4))
        opt = tx.init(params)

        def loss_fn(p, x, m, v, y, key):
            logits = net.apply({"params": p}, x, m, v, train=True, rngs={"dropout": key})
            onehot = jax.nn.one_hot(jnp.maximum(y, 0), 10) * 0.9 + 0.01           # label smoothing
            ce = -(onehot * jax.nn.log_softmax(logits)).sum(-1)
            w = (y >= 0).astype(jnp.float32)
            return (ce * w).sum() / jnp.maximum(w.sum(), 1.0)

        @jax.jit
        def step(p, o, x, m, v, y, key):
            l, g = jax.value_and_grad(loss_fn)(p, x, m, v, y, key)
            upd, o = tx.update(g, o, p)
            return optax.apply_updates(p, upd), o, l

        @jax.jit
        def val_loss(p, x, m, v, y):
            logits = net.apply({"params": p}, x, m, v, train=False)
            ce = -(jax.nn.one_hot(jnp.maximum(y, 0), 10) * jax.nn.log_softmax(logits)).sum(-1)
            w = (y >= 0).astype(jnp.float32)
            return (ce * w).sum() / jnp.maximum(w.sum(), 1.0)

        key = jax.random.PRNGKey(self.seed + 1000 * self.n_fits)
        best, best_p = np.inf, params
        t0 = time.time()
        for ep in range(epochs):
            for t in rng.permutation(tr_days):
                x, m, v = dd.window(int(t))
                key, sub = jax.random.split(key)
                params, opt, _ = step(params, opt, x, m, v, Y[t], sub)
            vl = float(np.mean([val_loss(params, *dd.window(int(t)), Y[t]) for t in va_days]))
            if vl < best:
                best, best_p = vl, params
            if verbose:
                print(f"    deep epoch {ep} val {vl:.4f} ({time.time()-t0:.0f}s)")
        self.params = best_p
        self.n_fits += 1
        self._pred = None
        return self

    def predict_day(self, dd: DeepData, t: int) -> np.ndarray:
        jax, jnp, nn, optax = _jax()
        if getattr(self, "_pred", None) is None:
            net = build_net()
            self._pred = jax.jit(lambda p, x, m, v: jax.nn.softmax(net.apply({"params": p}, x, m, v, train=False)))
        x, m, v = dd.window(t)
        return np.asarray(self._pred(self.params, x, m, v))                     # [N, 10]

    # ---- persistence
    def save(self, path: Path):
        from flax import serialization
        path.mkdir(parents=True, exist_ok=True)
        (path / "deep.msgpack").write_bytes(serialization.to_bytes(self.params))
        (path / "deep.json").write_text(json.dumps({"seed": self.seed, "n_fits": self.n_fits}))

    @classmethod
    def load(cls, path: Path, dd: DeepData):
        from flax import serialization
        jax, jnp, nn, optax = _jax()
        meta = json.loads((path / "deep.json").read_text())
        m = cls(meta["seed"])
        m.n_fits = meta["n_fits"]
        t = len(dd.dates) - 1
        template = build_net().init(jax.random.PRNGKey(0), *dd.window(t))["params"]
        m.params = serialization.from_bytes(template, (path / "deep.msgpack").read_bytes())
        return m
