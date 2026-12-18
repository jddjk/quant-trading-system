"""Global-macro signal-stacking experiment: oracle bounds, reverse engineering, online stacking grid.

    python -m qts.gmacro.experiment                       quick grid (2 jobs, a few minutes)
    python -m qts.gmacro.experiment --grid full --jobs 6  one-at-a-time parameter sweep + per-group ablations
    python -m qts.gmacro.experiment --grid huge --jobs 6  full factorial of learner parameters (~1-2 h, local PC)

Cluster (see docs/CLUSTER.md): --prefetch on a node with internet, then an array of
    --grid huge --shard K/N --out DIR      (task K of N) and finally   --merge DIR --out DIR

Selection uses 2008-2016 only; 2017-2026 is reported, never used to choose. Outputs (default
<QTS_HOME or repo>/reports/gmacro): trials.csv, oracle.csv, robust_predictors.csv, fingerprints.csv,
learner_ic.csv, meta_weights_H*.csv, navs.csv, snapshot.csv, ablation.csv, GMACRO_RESULTS.md.
"""
from __future__ import annotations

import argparse
import math
import os
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import REPORTS_DIR
from ..research.run_stacking import deflated_sharpe
from . import learners as L
from .catalog import CASH
from .portfolio import LIVE, benchmark_targets, period_stats, run, targets

SELECT = ("2008-01-01", "2016-12-31")
HOLDOUT = ("2017-01-01", None)
PERIODS = {"sel": SELECT, "hold": HOLDOUT, "full": (LIVE, None)}
PORTFOLIOS = {"tilt0.5": dict(tilt=0.5), "tilt1": dict(tilt=1.0), "top8": dict(topk=8),
              "tilt1+cash": dict(tilt=1.0, cash=True)}
_S: dict = {}


def _state():
    if not _S:
        warnings.filterwarnings("ignore", category=RuntimeWarning)
        from .data import build
        from .signals import asset_signals, macro_signals
        md = build()
        raw, Z, meta = macro_signals(md)
        _S.update(md=md, raw=raw, Z=Z, meta=meta, asg=asset_signals(md), oo=md.open_returns(), rf=md.rf)
    return _S


# --------------------------------------------------------------------------------------------- one grid job
def run_job(spec: dict) -> dict:
    try:
        return _run_job(spec)
    except Exception as e:  # noqa: BLE001 - one bad job must not stop a multi-hour grid
        import traceback
        return dict(rows=[], navs={}, seconds=0.0, spec=spec, error=f"{type(e).__name__}: {e}",
                    trace=traceback.format_exc())


def _run_job(spec: dict) -> dict:
    S = _state()
    t0 = time.time()
    H = spec["H"]
    g = L.make_grid(S["md"], S["Z"], S["asg"], H, features=spec.get("features"))
    p = spec.get("params", {})
    fcs = L.learner_suite(g, p)
    _, labels = L.cluster(g, n_clusters=p.get("n_clusters", 6), k=p.get("pca_k", 8), return_labels=True)
    scores = {f"single:{k}": L.csz(v / g.volH, g.elig) for k, v in fcs.items()}
    meta_w = {}
    for mode, reg in (("equal", None), ("icir", None), ("icir_regime", labels)):
        comb, W, ics = L.meta(g, fcs, mode="equal" if mode == "equal" else "icir", regime=reg)
        scores[f"meta:{mode}"] = comb
        meta_w[mode] = W
    rp = run(targets(g, None, H), S["oo"], S["rf"])["nav"]
    rows, navs = [], {}
    ysh = g.Y / g.volH
    for sname, sc in scores.items():
        ic = _ic_series(sc, ysh, g)
        for pname, kw in PORTFOLIOS.items():
            res = run(targets(g, sc, H, **kw), S["oo"], S["rf"])
            st = period_stats(res["nav"], S["rf"], rp, PERIODS)
            rows.append(dict(job=spec["name"], family=spec.get("family", "base"), H=H, score=sname, portfolio=pname,
                             turnover=res["stats"].get("turnover"), ic_sel=ic[SELECT[0]:SELECT[1]].mean(),
                             ic_hold=ic[HOLDOUT[0]:].mean(), **st))
            if spec.get("keep_navs") and (sname.startswith("meta") or pname == "tilt1"):
                navs[f"H{H} {sname} {pname}"] = res["nav"]
    out = dict(rows=rows, navs=navs, seconds=time.time() - t0, spec=spec)
    if spec.get("detail"):
        out["learner_ic"] = {k: L.realised_ic(g, v) for k, v in fcs.items()}
        out["dates"] = g.dates
        out["meta_w"] = meta_w
        out["rp_nav"] = rp
        out["snapshot"] = _snapshot(g, scores, fcs, H)
    return out


def _ic_series(sc, ysh, g) -> pd.Series:
    out = np.full(len(g.dates), np.nan)
    for i in range(len(g.dates)):
        m = g.elig[i] & np.isfinite(ysh[i]) & (sc[i] != 0)
        if m.sum() >= 8:
            out[i] = pd.Series(sc[i, m]).corr(pd.Series(ysh[i, m]), method="spearman")
    return pd.Series(out, index=g.dates)


def _snapshot(g, scores, fcs, H) -> pd.DataFrame:
    i = len(g.dates) - 1
    t = targets(g, scores["meta:icir"], H, tilt=1.0, live=str(g.dates[i].date())).iloc[-1]
    base = targets(g, None, H, live=str(g.dates[i].date())).iloc[-1]
    df = pd.DataFrame({"class": [L.asset_class(a) for a in g.assets] + ["cash"],
                       "score_meta_icir": list(scores["meta:icir"][i]) + [np.nan],
                       "w_risk_parity": base.values, "w_stack_tilt1": t.values}, index=list(g.assets) + [CASH])
    for k, v in fcs.items():
        df[f"z_{k}"] = list(L.csz(v / g.volH, g.elig)[i]) + [np.nan]
    df.insert(0, "date", g.dates[i].date())
    df.insert(1, "H", H)
    return df


# --------------------------------------------------------------------------------------------- oracle
def oracle(jobs: int = 1) -> pd.DataFrame:
    S = _state()
    rows = []
    rng = np.random.default_rng(7)
    for H in (5, 20, 60):
        g = L.make_grid(S["md"], S["Z"], S["asg"], H)
        ysh = g.Y / g.volH
        perfect = L.csz(np.where(np.isfinite(ysh), ysh, np.nan), g.elig)
        rp = run(targets(g, None, H), S["oo"], S["rf"])["nav"]
        for rho in (1.0, 0.5, 0.3, 0.2, 0.1, 0.05, 0.0):
            noise = rng.standard_normal(perfect.shape)
            sc = np.where(perfect != 0, rho * perfect + math.sqrt(1 - rho ** 2) * noise, 0.0)
            sc = L.csz(sc, g.elig & (perfect != 0))
            ic = _ic_series(sc, ysh, g)
            for pname in ("tilt1", "top8"):
                kw = PORTFOLIOS[pname]
                t = targets(g, sc, H, **kw)
                res = run(t, S["oo"], S["rf"])
                gross = L_sim_gross(t, S)
                st = period_stats(res["nav"], S["rf"], rp, PERIODS)
                rows.append(dict(H=H, rho=rho, portfolio=pname, ic=ic.mean(), turnover=res["stats"]["turnover"],
                                 sharpe_gross_full=gross, **st))
        rows.append(dict(H=H, rho=np.nan, portfolio="risk parity", **period_stats(rp, S["rf"], None, PERIODS)))
    return pd.DataFrame(rows)


def L_sim_gross(t, S) -> float:
    from ..research.sim import simulate
    res = simulate(t, S["oo"], S["rf"], start=LIVE, cost=0.0)
    return period_stats(res["nav"], S["rf"], None, {"full": (LIVE, None)}).get("sharpe_full", np.nan)


# --------------------------------------------------------------------------------------------- reverse engineering
def reverse_engineer(H: int = 60):
    """Look-ahead descriptive statistics: which macro signals preceded each asset class's returns.

    robust predictors: time-series rank IC of each signal vs the class's next-H excess return (Sharpe units),
    in two halves (2003-2014, 2015-2026); 'robust' = same sign in both halves.
    fingerprints: mean macro z when a class was the oracle's best class over the next H days."""
    S = _state()
    g = L.make_grid(S["md"], S["Z"], S["asg"], H)
    ysh = pd.DataFrame(g.Y / g.volH, index=g.dates, columns=g.assets)
    cls = pd.Series({a: L.asset_class(a) for a in g.assets})
    cret = ysh.T.groupby(cls).mean().T
    Z = pd.DataFrame(g.Z, index=g.dates, columns=g.feats)
    halves = {"ic_2003_14": ("2003", "2014"), "ic_2015_26": ("2015", "2026")}
    rows = []
    for c in cret:
        for f in Z:
            r = {"class": c, "signal": f, "group": S["meta"].loc[f, "group"]}
            for k, (a, b) in halves.items():
                x, y = Z.loc[a:b, f], cret.loc[a:b, c]
                ok = y.notna() & (x != 0)
                r[k] = x[ok].corr(y[ok], method="spearman") if ok.sum() > 100 else np.nan
            rows.append(r)
    rob = pd.DataFrame(rows)
    rob["same_sign"] = np.sign(rob.ic_2003_14) == np.sign(rob.ic_2015_26)
    rob["min_abs"] = np.where(rob.same_sign, np.minimum(rob.ic_2003_14.abs(), rob.ic_2015_26.abs()), 0.0)
    rob = rob.sort_values("min_abs", ascending=False)
    best = cret.dropna(how="all").idxmax(axis=1)
    zc = Z.loc[best.index]
    fp = []
    for c in cret:
        sel = zc[best == c]
        if len(sel) < 20:
            continue
        d = (sel.mean() - zc.mean()).sort_values()
        fp.append(dict(class_=c, share=len(sel) / len(zc),
                       high=", ".join(f"{k} {v:+.2f}" for k, v in d.iloc[::-1][:5].items()),
                       low=", ".join(f"{k} {v:+.2f}" for k, v in d[:5].items())))
    return rob, pd.DataFrame(fp).rename(columns={"class_": "class"})


# --------------------------------------------------------------------------------------------- grid
GROUPS = ["rates_us", "inflation", "credit", "liquidity", "fx_carry", "commodities", "valuation", "equity_global",
          "leading", "labour", "vol"]


def specs(grid: str) -> list[dict]:
    S = _state()
    out = []
    for H in (20, 60):
        out.append(dict(name=f"base H{H}", H=H, family="base", detail=True, keep_navs=True))
        if grid == "huge":
            import itertools
            for w, lam, pk, kk, nc in itertools.product([260, 520, None], [0.3, 1.0, 3.0], [5, 8, 12], [20, 40, 80],
                                                        [4, 6, 8]):
                p = dict(window=w, ridge_lam=lam, pca_k=pk, knn_k=kk, n_clusters=nc)
                out.append(dict(name=f"H{H} " + " ".join(f"{k}={v}" for k, v in p.items()), H=H, family="factorial",
                                params=p))
            continue
        if grid != "full":
            continue
        for k, vals in {"window": [260, None], "ridge_lam": [0.3, 3.0], "pca_k": [5, 12], "knn_k": [20, 80],
                        "n_clusters": [4, 8], "tsic_top": [5, 20]}.items():
            for v in vals:
                out.append(dict(name=f"H{H} {k}={v}", H=H, family=f"param:{k}", params={k: v}))
        feats = S["meta"]
        for grp in GROUPS:
            inside = list(feats.index[feats.group == grp])
            if not inside:
                continue
            out.append(dict(name=f"H{H} only {grp}", H=H, family="only_group", group=grp, features=inside))
            out.append(dict(name=f"H{H} drop {grp}", H=H, family="drop_group", group=grp,
                            features=[f for f in feats.index if f not in inside]))
    return out


def _bench(S) -> tuple[pd.DataFrame, dict]:
    g = L.make_grid(S["md"], S["Z"], S["asg"], 20)
    bt = benchmark_targets(g, S["asg"]["trend200"])
    rp = run(bt["Risk parity (inv vol)"], S["oo"], S["rf"])["nav"]
    rows, navs = [], {}
    for k, t in bt.items():
        res = run(t, S["oo"], S["rf"])
        navs[k] = res["nav"]
        rows.append(dict(benchmark=k, turnover=res["stats"].get("turnover"),
                         **period_stats(res["nav"], S["rf"], rp, PERIODS)))
    return pd.DataFrame(rows), navs


def main(argv=None):
    ap = argparse.ArgumentParser(description="Global-macro signal stacking experiment")
    ap.add_argument("--grid", default="quick", choices=["quick", "full", "huge"])
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument("--out", default=str(REPORTS_DIR / "gmacro"))
    ap.add_argument("--skip-oracle", action="store_true")
    ap.add_argument("--prefetch", action="store_true", help="download and cache the data, then stop (cluster login node)")
    ap.add_argument("--shard", default=None, help="K/N: run only every N-th job starting at K (1-based); saves "
                                                  "shard_K_of_N.pkl in --out and stops (one task of a cluster array)")
    ap.add_argument("--merge", nargs="+", default=None, help="folders with shard_*.pkl: combine them and write the report")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    S = _state()
    os.environ["QTS_OFFLINE"] = "1"                     # workers reuse the cache just written
    print(f"[gmacro] data: {len(S['Z'].columns)} macro signals, {len(S['md'].assets)} assets, "
          f"{S['md'].dates[0].date()}..{S['md'].dates[-1].date()}", flush=True)
    if a.prefetch:
        return
    if a.merge:
        files = sorted({f for d in a.merge for f in Path(d).glob("shard_*_of_*.pkl")})
        results, grids = [], set()
        for f in files:
            blob = pd.read_pickle(f)
            results += blob["results"]
            grids.add(blob["grid"])
        print(f"[gmacro] merging {len(files)} shards, {len(results)} jobs", flush=True)
        finalize(results, out, "+".join(sorted(grids)), a.skip_oracle, t0)
        return
    sp = specs(a.grid)
    if a.shard:
        k, n = (int(x) for x in a.shard.split("/"))
        sp = sp[k - 1::n]
    results = run_specs(sp, a.jobs, t0)
    if a.shard:
        pd.to_pickle(dict(grid=a.grid, shard=a.shard, results=results), out / f"shard_{k}_of_{n}.pkl")
        print(f"[gmacro] shard {a.shard}: {len(results)} jobs saved in {time.time() - t0:.0f}s", flush=True)
        return
    finalize(results, out, a.grid, a.skip_oracle, t0)


def run_specs(sp: list[dict], jobs: int, t0: float) -> list[dict]:
    results = []
    with ProcessPoolExecutor(max(1, jobs)) as ex:
        for r in ex.map(run_job, sp):
            if "error" in r:
                print(f"[gmacro] {r['spec']['name']:32s} FAILED {r['error']}\n{r['trace']}", flush=True)
                continue
            results.append(r)
            print(f"[gmacro] {r['spec']['name']:32s} {r['seconds']:6.0f}s  ({time.time() - t0:5.0f}s total)", flush=True)
    return results


def finalize(results: list[dict], out: Path, grid: str, skip_oracle: bool, t0: float):
    S = _state()
    trials = pd.DataFrame([row for r in results for row in r["rows"]])
    trials.to_csv(out / "trials.csv", index=False)
    bench, bnavs = _bench(S)
    bench.to_csv(out / "benchmarks.csv", index=False)
    navs = dict(bnavs)
    snap, lic = [], {}
    for r in results:
        navs.update(r["navs"])
        if "snapshot" in r:
            H = r["spec"]["H"]
            snap.append(r["snapshot"])
            lic[H] = pd.DataFrame(r["learner_ic"], index=r["dates"])
            for mode, W in r["meta_w"].items():
                W.to_csv(out / f"meta_weights_H{H}_{mode}.csv")
    pd.DataFrame(navs).to_csv(out / "navs.csv")
    pd.concat(snap).to_csv(out / "snapshot.csv")
    lic_tab = pd.concat({H: pd.DataFrame({"ic_sel": d.loc[SELECT[0]:SELECT[1]].mean(), "ic_hold": d.loc[HOLDOUT[0]:].mean(),
                                          "ic_last3y": d.iloc[-156:].mean()}) for H, d in lic.items()}, names=["H", "learner"])
    lic_tab.to_csv(out / "learner_ic.csv")
    rob, fp = reverse_engineer(60)
    rob.to_csv(out / "robust_predictors.csv", index=False)
    fp.to_csv(out / "fingerprints.csv", index=False)
    orc = None
    if not skip_oracle:
        orc = oracle()
        orc.to_csv(out / "oracle.csv", index=False)
    abl = ablation(trials) if trials.family.isin(["only_group", "drop_group"]).any() else None
    if abl is not None:
        abl.to_csv(out / "ablation.csv", index=False)
    write_results(out, trials, bench, lic_tab, rob, fp, orc, abl, pd.concat(snap), S, time.time() - t0, grid)
    print(f"[gmacro] done in {time.time() - t0:.0f}s -> {out}", flush=True)


def ablation(trials: pd.DataFrame) -> pd.DataFrame:
    sel = trials[(trials.score == "meta:icir") & (trials.portfolio == "tilt1")]
    base = sel[sel.family == "base"].set_index("H")
    rows = []
    for _, r in sel[sel.family.isin(["only_group", "drop_group"])].iterrows():
        b = base.loc[r.H]
        rows.append(dict(H=r.H, kind=r.family, group=r.job.split(" ", 2)[2], ic_sel=r.ic_sel, ic_hold=r.ic_hold,
                         sharpe_sel=r.sharpe_sel, sharpe_hold=r.sharpe_hold, d_sharpe_sel=r.sharpe_sel - b.sharpe_sel,
                         d_sharpe_hold=r.sharpe_hold - b.sharpe_hold, ir_hold=r.ir_hold))
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- report
def _md(df: pd.DataFrame, floatfmt="{:.2f}") -> str:
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda v: "" if pd.isna(v) else floatfmt.format(v))
    head = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return head + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False))


def write_results(out, trials, bench, lic, rob, fp, orc, abl, snap, S, secs, grid):
    n = len(trials)
    best = trials.sort_values("sharpe_sel", ascending=False).iloc[0]
    yrs_sel = 9.0
    dsr = deflated_sharpe(best.sharpe_sel, trials.sharpe_sel.dropna().to_numpy(), int(yrs_sel * 252))
    top = trials.sort_values("sharpe_sel", ascending=False).head(12)
    cols = ["job", "H", "score", "portfolio", "turnover", "ic_sel", "ic_hold", "sharpe_sel", "sharpe_hold",
            "cagr_hold", "mdd_hold", "ir_sel", "ir_hold"]
    fam = trials.assign(kind=trials.score.str.split(":").str[0] + ":" + trials.score.str.split(":").str[1])
    fam = fam.groupby(["H", "score"]).agg(n=("job", "size"), sharpe_sel=("sharpe_sel", "median"),
                                          sharpe_hold=("sharpe_hold", "median"), ir_hold=("ir_hold", "median"),
                                          ic_hold=("ic_hold", "median")).reset_index()
    L_ = [f"# Global-macro signal stacking: results ({pd.Timestamp.today().date()}, grid={grid}, {n} trials, "
          f"{secs / 60:.0f} min)\n",
          "Generated by `python -m qts.gmacro.experiment`. Selection on 2008-2016 (`_sel`), 2017-2026 reported "
          "(`_hold`). Net of 0.28% per unit traded. IR is against risk parity on the same schedule.\n",
          f"Signals: {len(S['Z'].columns)} macro ("
          + ", ".join(f"{k} {v}" for k, v in S['meta'].group.value_counts().items())
          + f"), assets: {len(S['md'].assets)} ETFs.\n",
          "## Benchmarks\n", _md(bench[["benchmark", "turnover", "sharpe_sel", "sharpe_hold", "cagr_hold", "mdd_hold",
                                        "ir_hold"]]), "\n"]
    if orc is not None:
        o = orc[orc.portfolio == "tilt1"].pivot_table(index="rho", columns="H", values="sharpe_full")
        oi = orc[orc.portfolio == "tilt1"].pivot_table(index="rho", columns="H", values="ic")
        og = orc[orc.portfolio == "tilt1"].pivot_table(index="rho", columns="H", values="sharpe_gross_full")
        L_ += ["## Oracle: net Sharpe 2008-2026 of a risk-parity tilt by forecast quality\n",
               "Rows: noise level (rho = 1 perfect foresight); cells: net Sharpe (measured cross-sectional IC, gross Sharpe).\n",
               _md(pd.DataFrame({H: [f"{o.loc[r, H]:.2f} (IC {oi.loc[r, H]:.2f}, gross {og.loc[r, H]:.2f})"
                                     for r in o.index] for H in o.columns}, index=o.index).sort_index(ascending=False)
                   .reset_index()), "\n"]
    L_ += ["## Learners: realised cross-sectional IC\n", _md(lic.reset_index(), "{:+.3f}"), "\n",
           "## Score families (median over portfolios and jobs)\n", _md(fam), "\n",
           f"## Top 12 by 2008-2016 Sharpe (of {n})\n", _md(top[cols]), "\n",
           f"Best in-sample: **{best.job} / {best.score} / {best.portfolio}**: Sharpe {best.sharpe_sel:.2f} (2008-16), "
           f"{best.sharpe_hold:.2f} (2017-26). Deflated Sharpe probability vs {n} trials: **{dsr:.2f}**.\n",
           "## Robust macro predictors (look-ahead descriptive, H=60): same sign in 2003-14 and 2015-26\n",
           _md(rob.head(25)[["class", "signal", "group", "ic_2003_14", "ic_2015_26"]], "{:+.3f}"), "\n",
           "## Fingerprints: macro state when each class was the best over the next 60 days\n", _md(fp, "{:.2f}"), "\n"]
    if abl is not None and len(abl):
        L_ += ["## Group ablation (meta:icir, tilt1)\n", _md(abl.sort_values(["H", "kind", "d_sharpe_hold"]), "{:+.3f}"), "\n"]
    s = snap[snap.H == snap.H.max()].sort_values("w_stack_tilt1", ascending=False)
    L_ += [f"## Current stack (H={int(snap.H.max())}, as of {s.date.iloc[0]})\n",
           _md(s[["class", "score_meta_icir", "w_risk_parity", "w_stack_tilt1"]].reset_index()
               .rename(columns={"index": "asset"}).head(15)), "\n"]
    (out / "GMACRO_RESULTS.md").write_text("\n".join(L_), encoding="utf-8")


if __name__ == "__main__":
    main()
