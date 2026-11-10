"""Strategy diagnostics: where did the losses come from, did the shift detectors react,
what ate the return, and what would have happened without each component.

All functions work on any Strategy; nothing here changes trading logic.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import CFG
from ..engine import Context, Engine
from ..regime.engine import CHI2_99_DOF6
from ..universe import TICKER_THEME


# --------------------------------------------------------------------------- running
def run_variant(ctx: Context, strategy, start: str, end: str | None = None, verbose=False,
                commission: float = 0.0) -> dict:
    dates = ctx.dates[(ctx.dates >= start) & ((ctx.dates <= end) if end else True)]
    strategy.bind(ctx, "walkforward", first_test_pos=ctx.pos[dates[0]])
    eng = Engine(ctx, strategy, mode="adjusted")
    eng.commission_rate = commission
    eng.record_weights = True
    for d in dates:
        eng.step(d)
    led = pd.DataFrame(eng.ledger).set_index("date")
    W = pd.DataFrame({d: w for d, w in eng.weights_log}).T.fillna(0.0)
    tr = pd.DataFrame(eng.trades)
    costs = tr.groupby("date")["cost"].sum() if len(tr) else pd.Series(dtype=float)
    return dict(name=strategy.name, ledger=led, W=W, trades=tr, costs=costs, decisions=eng.decisions)


# --------------------------------------------------------------------------- attribution
def attribution(res: dict, ctx: Context, bench: str = "QQQ") -> pd.DataFrame:
    """Daily decomposition of (strategy - benchmark) return:

      selection = sum_stocks w_i r_i - E * r_bench     (stock picking, at the invested weight)
      exposure  = (E - 1) * r_bench                    (being under/over-invested vs 100% benchmark)
      bonds     = sum_bonds w_b r_b
      costs     = - trading costs / NAV
      residual  = what is left (intraday rebalancing at the open, rounding)
    Weights are end-of-previous-day; returns close-to-close (dividends included).
    """
    led, W = res["ledger"], res["W"]
    nav = led["nav"]
    rp = nav.pct_change()
    rb = ctx.md.context.close[bench].pct_change().reindex(nav.index)
    R = ctx.rets.reindex(index=nav.index, columns=W.columns).fillna(0.0)
    Wp = W.reindex(nav.index).fillna(0.0).shift(1)
    bonds = [c for c in W.columns if c in CFG.bond_tickers]
    eq = [c for c in W.columns if c not in bonds]
    E = Wp[eq].sum(axis=1)
    S = (Wp[eq] * R[eq]).sum(axis=1)
    B = (Wp[bonds] * R[bonds]).sum(axis=1) if bonds else 0.0
    cost = -(res["costs"].reindex(nav.index).fillna(0.0) / nav.shift(1))
    out = pd.DataFrame({"strategy": rp, "bench": rb, "selection": S - E * rb, "exposure": (E - 1) * rb,
                        "bonds": B, "costs": cost, "equity_w": E, "regime": led["regime"].shift(1)})
    out["residual"] = out["strategy"] - out["bench"] - out[["selection", "exposure", "bonds", "costs"]].sum(axis=1)
    # theme-level selection: sum_{i in theme} w_i (r_i - r_bench)
    rel = R[eq].sub(rb, axis=0)
    contrib = (Wp[eq] * rel)
    themes = pd.Series({c: TICKER_THEME.get(c, "index_fund") for c in eq})
    out = out.join(contrib.T.groupby(themes).sum().T.add_prefix("theme:"))
    return out.iloc[1:]


def summarize_attribution(att: pd.DataFrame) -> pd.DataFrame:
    cols = ["strategy", "bench", "selection", "exposure", "bonds", "costs", "residual"]
    ann = lambda df: df[cols].mean() * 252
    rows = {"ALL": ann(att)}
    for y, g in att.groupby(att.index.year):
        rows[str(y)] = g[cols].sum()          # calendar-year arithmetic sums
    for r, g in att.groupby("regime"):
        rows[f"regime={r} (ann.)"] = ann(g)
        rows[f"regime={r} (days)"] = pd.Series({c: len(g) for c in cols})
    return pd.DataFrame(rows).T


# --------------------------------------------------------------------------- drawdown episodes
def drawdown_episodes(nav: pd.Series, min_depth: float = 0.08) -> list[dict]:
    peak_val, peak_dt, eps, cur = nav.iloc[0], nav.index[0], [], None
    for d, v in nav.items():
        if v >= peak_val:
            if cur is not None:
                cur["recovery"] = d
                eps.append(cur)
                cur = None
            peak_val, peak_dt = v, d
        else:
            dd = v / peak_val - 1
            if cur is None and dd <= -min_depth:
                cur = dict(peak=peak_dt, trough=d, depth=dd, recovery=None)
            elif cur is not None and dd < cur["depth"]:
                cur.update(trough=d, depth=dd)
    if cur is not None:
        eps.append(cur)
    return sorted(eps, key=lambda e: e["depth"])


def episode_table(res: dict, att: pd.DataFrame, ctx: Context, n: int = 8) -> pd.DataFrame:
    nav = res["ledger"]["nav"]
    reg = ctx.regime
    rows = []
    wdro = {pd.Timestamp(d["date"]): d.get("wdro_eps", 0.0) for d in res["decisions"]}
    wdro = pd.Series(wdro).sort_index() if wdro else pd.Series(dtype=float)
    for e in drawdown_episodes(nav)[:n]:
        p, t = e["peak"], e["trough"]
        win = att.loc[p:t].iloc[1:]
        rr = reg.loc[p:t]
        pre = reg.loc[:t].iloc[-(len(rr) + 20):]          # include 20 days before the peak

        def first(mask):
            m = mask[mask]
            return m.index[0] if len(m) else None

        first_def = first(pre["level"] > 0)
        first_maha = first(pre["maha"] > CHI2_99_DOF6)
        first_cp = first((pre["cp_prob"] > 0.5) & (pre["spy_ret21"] < 0))
        days = lambda d: (None if d is None else int(np.busday_count(p.date(), d.date())))
        themes = win.filter(like="theme:").sum().sort_values()
        worst = W_losers(res, ctx, p, t)
        rows.append(dict(
            peak=p.date(), trough=t.date(), recovery=e["recovery"].date() if e["recovery"] is not None else "not yet",
            depth=e["depth"], qqq=ctx.md.context.close["QQQ"].loc[t] / ctx.md.context.close["QQQ"].loc[p] - 1,
            spy=ctx.md.context.close["SPY"].loc[t] / ctx.md.context.close["SPY"].loc[p] - 1,
            equity_w_at_peak=win["equity_w"].iloc[0] if len(win) else np.nan,
            equity_w_at_trough=win["equity_w"].iloc[-1] if len(win) else np.nan,
            first_defensive_regime_days=days(first_def), first_maha_days=days(first_maha), first_bocpd_days=days(first_cp),
            peak_to_trough_days=int(np.busday_count(p.date(), t.date())),
            max_wdro_eps=float(wdro.loc[p:t].max()) if len(wdro.loc[p:t]) else 0.0,
            selection=win["selection"].sum(), exposure=win["exposure"].sum(), bonds=win["bonds"].sum(),
            worst_theme=f"{themes.index[0].split(':')[1]} {themes.iloc[0]*100:+.1f}%" if len(themes) else "",
            worst_names=worst))
    return pd.DataFrame(rows)


def W_losers(res, ctx, p, t, k=4) -> str:
    W = res["W"].reindex(ctx.dates).loc[p:t].fillna(0.0).shift(1).iloc[1:]
    R = ctx.rets.reindex(index=W.index, columns=W.columns).fillna(0.0)
    c = (W * R).sum().sort_values()
    return ", ".join(f"{k_} {v*100:+.1f}%" for k_, v in c.head(k).items() if v < 0)


# --------------------------------------------------------------------------- regime counterfactuals
def regime_spells(ctx: Context, start, end) -> list[tuple]:
    r = ctx.regime.loc[start:end, "regime"]
    blk = (r != r.shift()).cumsum()
    return [(g.index[0], g.index[-1], g.iloc[0]) for _, g in r.groupby(blk) if g.iloc[0] != "bull"]


def regime_counterfactual(with_reg: dict, without_reg: dict, ctx: Context, after: int = 20) -> pd.DataFrame:
    """For every non-bull spell: return with the regime overlay vs. the same strategy that ignored it,
    over the spell plus `after` trading days (re-entry lag is part of the cost)."""
    a, b = with_reg["ledger"]["nav"], without_reg["ledger"]["nav"]
    q = ctx.md.context.close["QQQ"]
    rows = []
    for s, e, kind in regime_spells(ctx, a.index[0], a.index[-1]):
        i0 = a.index.get_loc(s)
        i1 = min(a.index.get_loc(e) + after, len(a) - 1)
        s0, e1 = a.index[max(i0 - 1, 0)], a.index[i1]
        ra, rb = a[e1] / a[s0] - 1, b[e1] / b[s0] - 1
        rows.append(dict(start=s.date(), end=e.date(), kind=kind, days=int(np.busday_count(s.date(), e.date())) + 1,
                         with_regime=ra, without_regime=rb, benefit=ra - rb, qqq=q[e1] / q[s0] - 1))
    return pd.DataFrame(rows)
