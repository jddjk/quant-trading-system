"""Intraday risk overlays on top of the daily macro_trend_tqqq signal: hourly-bar study incl. pre/after market.

    python -m qts.intraday.research      -> reports/INTRADAY.md data (reports/intraday/)

Base: the daily strategy's TQQQ exposure, decided at each close and traded at ~10:30 the next morning.
Overlays (parameters fixed a priori, not fitted):
  V  live volatility sizing : exposure <= base * min(1, sigma_target / sigma_live), sigma_live = EWMA of bar
                              returns (half-life ~1 trading day); cuts at once, adds back only on the daily step
  F  intraday trend flip     : QQQ crosses the daily rule's 200-day level by more than 1% -> act at once
  S  trailing stop           : TQQQ falls 3 x its daily volatility (20d) x sqrt(2) below its peak since entry
                              -> exit; re-enter only when the daily signal is re-confirmed on a later close
  J  crash bar               : one bar falls more than 3 x sigma_live -> halve at once
Costs: 0.25% commission + half-spread (0.03% regular hours, 0.15% pre/after market) per trade; fills at the
close of the bar AFTER the signal bar.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

FEE = 0.0025
SPREAD = {"regular": 0.0003, "extended": 0.0015}


def load_bars(interval="1h", period="730d", tickers=("TQQQ", "QQQ")) -> pd.DataFrame:
    import yfinance as yf
    d = yf.download(list(tickers), period=period, interval=interval, prepost=True, progress=False,
                    auto_adjust=True)["Close"]
    d.index = d.index.tz_convert("America/New_York")
    return d.ffill().dropna()


def session_of(ts) -> str:
    m = ts.hour * 60 + ts.minute
    return "regular" if 9 * 60 + 30 <= m < 16 * 60 else "extended"


@dataclass(frozen=True)
class Overlay:
    vol: bool = False
    flip: bool = False
    stop: bool = False
    jump: bool = False
    sigma_target: float = 0.45
    hl_bars: float = 16.0          # EWMA half-life in bars (~1 trading day of hourly bars incl. extended hours)
    flip_buf: float = 0.01
    stop_k: float = 3.0
    jump_k: float = 3.0
    band: float = 0.10


def daily_base(daily: dict) -> pd.DataFrame:
    """Daily macro_trend_tqqq TQQQ exposure (decided at the close), the 200-day level and 20d TQQQ vol."""
    from ..macro_letf.research import fred_features, macro_regime
    from ..macro_letf.data import macro
    q, t = daily["QQQ"], daily["TQQQ"]
    ma = q.rolling(200, min_periods=150).mean()
    vol = np.log(t).diff().rolling(20, min_periods=15).std() * np.sqrt(252)
    m21 = q / q.shift(21) - 1
    try:
        reg = macro_regime(fred_features(macro()).reindex(q.index, method="ffill"))
    except Exception:
        reg = pd.Series("unknown", index=q.index)
    full = np.minimum(1.0, 0.45 / vol.clip(lower=0.05))
    up = q > ma
    early = (~up) & reg.isin(["deflation", "goldilocks"]) & (m21 > 0)
    E = np.where(up, full, np.where(early, 0.5 * full, 0.0))
    E = pd.Series(E, index=q.index) * np.where(reg == "stagflation", 0.5, 1.0)
    return pd.DataFrame({"E": E, "ma200": ma, "vol20": vol, "full": full})


def simulate(bars: pd.DataFrame, base: pd.DataFrame, ov: Overlay) -> dict:
    t, q = bars["TQQQ"], bars["QQQ"]
    r = np.log(t).diff().fillna(0.0)
    bars_per_year = len(bars) / ((bars.index[-1] - bars.index[0]).days / 365.25)
    lam = 1 - 0.5 ** (1 / ov.hl_bars)
    bdates = pd.DatetimeIndex(base.index)
    w, nav, var = 0.0, 1.0, None
    peak = stop_px = None
    stopped = False
    pending, out, trades, fees = None, [], 0, 0.0
    last_day, daily_done = None, True
    base_E = ma200 = vol20 = np.nan
    prev_close_t = np.nan
    for i, ts in enumerate(bars.index):
        ri = float(r.iloc[i])
        ret = float(np.expm1(ri))
        nav *= 1 + w * ret
        w = w * (1 + ret) / (1 + w * ret) if w else 0.0
        var_prev = var
        var = ri ** 2 if var is None else (1 - lam) * var + lam * ri ** 2
        sig_live = np.sqrt(var * bars_per_year)
        px_t, px_q = float(t.iloc[i]), float(q.iloc[i])
        if pending is not None:                                          # fill at this bar's close
            tr = abs(pending - w)
            c = tr * (FEE + SPREAD[session_of(ts)])
            nav *= 1 - c
            fees += c
            trades += 1
            if pending > 0 and w == 0:
                peak = px_t
            w = pending
            pending = None
        d = ts.date()
        if d != last_day:                                                # yesterday's daily decision is known
            k = bdates.searchsorted(pd.Timestamp(d)) - 1
            if k >= 0:
                row = base.iloc[k]
                base_E, ma200, vol20 = float(row["E"]), float(row["ma200"]), float(row["vol20"])
                prev_close_t = float(row["tclose"])
            last_day, daily_done = d, False
        if w > 0:
            peak = px_t if peak is None else max(peak, px_t)
        live_scale = min(1.0, vol20 / max(sig_live, 1e-6)) if (ov.vol and np.isfinite(vol20)) else 1.0
        tgt = None
        if not daily_done and ts.hour * 60 + ts.minute >= 10 * 60:          # daily step ~10:30
            daily_done = True
            if stopped and base_E > 0 and stop_px is not None and prev_close_t > stop_px:
                stopped = False                                           # re-confirmed on a later close
            E = 0.0 if (ov.stop and stopped) else base_E * live_scale
            if abs(E - w) > ov.band or (E == 0 and w > 0) or (E > 0 and w == 0):
                tgt = E
        if w > 0:
            if ov.vol and w > base_E * live_scale + ov.band:
                tgt = base_E * live_scale
            if ov.jump and var_prev is not None and ri < -ov.jump_k * np.sqrt(var_prev) and ri < -0.02:
                tgt = min(tgt if tgt is not None else w, 0.5 * w)
            if ov.flip and np.isfinite(ma200) and px_q < ma200 * (1 - ov.flip_buf):
                tgt = 0.0
            if ov.stop and peak is not None and np.isfinite(vol20) and \
                    px_t < peak * np.exp(-ov.stop_k * vol20 / np.sqrt(252) * np.sqrt(2)):
                tgt, stopped, stop_px = 0.0, True, px_t
        elif ov.flip and base_E == 0 and not stopped and np.isfinite(ma200) and px_q > ma200 * (1 + ov.flip_buf) \
                and np.isfinite(vol20):
            tgt = min(1.0, 0.45 / max(vol20, 0.05)) * live_scale
        if tgt is not None and abs(tgt - w) > 1e-6:
            pending = tgt
        out.append((ts, nav, w))
    s = pd.DataFrame(out, columns=["ts", "nav", "w"]).set_index("ts")
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    return dict(nav=s["nav"], w=s["w"], trades=trades / yrs, fees=fees / yrs)


def run(out_dir="reports/intraday"):
    from pathlib import Path
    import yfinance as yf
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    daily = yf.download(["TQQQ", "QQQ"], start="2021-01-01", auto_adjust=True, progress=False)["Close"].ffill()
    base = daily_base(daily)
    base["tclose"] = daily["TQQQ"]
    variants = {"daily only (base)": Overlay(), "V live volatility sizing": Overlay(vol=True),
                "F intraday trend flip": Overlay(flip=True), "S trailing stop": Overlay(stop=True),
                "J crash-bar cut": Overlay(jump=True), "V+J": Overlay(vol=True, jump=True),
                "V+F": Overlay(vol=True, flip=True), "V+F+J": Overlay(vol=True, flip=True, jump=True),
                "V+F+S+J (all)": Overlay(vol=True, flip=True, stop=True, jump=True)}
    rows, navs = {}, {}
    for interval, period in (("1h", "730d"), ("5m", "60d")):
        bars = load_bars(interval, period)
        start = bars.index[0]
        b = base[base.index >= (start - pd.Timedelta(days=5)).tz_localize(None)]
        for name, ov in variants.items():
            if interval == "5m":
                ov = Overlay(**{**ov.__dict__, "hl_bars": ov.hl_bars * 12})
            res = simulate(bars, base, ov)
            st = stats(res["nav"])
            rows[(interval, name)] = dict(**st, trades_per_yr=res["trades"], fee_drag=res["fees"],
                                          avg_exposure=res["w"].mean())
            navs[(interval, name)] = res["nav"]
            print(f"{interval} {name:28s} CAGR {st['cagr']:+.1%} sh {st['sharpe']:.2f} mdd {st['mdd']:.0%} "
                  f"trades/yr {res['trades']:.0f}", flush=True)
    tab = pd.DataFrame(rows).T
    tab.to_csv(out / "summary.csv")
    h = pd.DataFrame({k[1]: v for k, v in navs.items() if k[0] == "1h"})
    h.to_csv(out / "navs_1h.csv")
    # event windows
    ev = {"Apr 2025 tariff crash": ("2025-03-25", "2025-05-15"), "Aug 2024 yen carry unwind": ("2024-07-10", "2024-08-20")}
    er = {}
    for lab, (a, b_) in ev.items():
        seg = h.loc[a:b_]
        if len(seg):
            er[lab] = {c: seg[c].iloc[-1] / seg[c].iloc[0] - 1 for c in seg}
            er[lab + " (max DD)"] = {c: (seg[c] / seg[c].cummax() - 1).min() for c in seg}
    pd.DataFrame(er).to_csv(out / "events.csv")
    print(pd.DataFrame(er).round(3).to_string())
    return tab


def stats(nav: pd.Series) -> dict:
    d = nav.groupby(nav.index.date).last()
    r = d.pct_change().dropna()
    yrs = len(r) / 252
    dd = (d / d.cummax() - 1).min()
    cagr = (d.iloc[-1] / d.iloc[0]) ** (1 / yrs) - 1
    return dict(cagr=cagr, vol=r.std() * np.sqrt(252), sharpe=r.mean() / r.std() * np.sqrt(252), mdd=dd,
                calmar=cagr / -dd if dd < 0 else np.nan)


if __name__ == "__main__":
    run()
