"""Macro-trend leveraged ETF strategy (no individual stocks). Research: reports/MACRO_LETF.md.

Core (robust, tested 2006-2026 on rebuilt leveraged-ETF histories):
  * hold TQQQ while the Nasdaq-100 (QQQ) is above its 200-day average,
  * sized so the position's volatility is ~45%/yr: weight = min(1, 0.45 / TQQQ 20-day volatility)
    (full size in calm markets, much smaller in turbulent ones, where daily-reset decay is worst).
Macro overlays, used only where the 2002-2026 data showed them reliable:
  * stagflation (growth weakening and inflation rising, from jobless claims, credit spreads, the yield curve,
    financial conditions, CPI and breakevens; publication delays respected): TQQQ at half size,
  * early re-entry: below the 200-day average, but disinflation + improving or easy conditions (quadrant
    "deflation" or "goldilocks") and a positive 1-month trend: TQQQ at half size,
  * defence while mostly out of TQQQ: TMF (3x long Treasuries) in the "deflation" quadrant if long bonds are
    trending up; UGL (2x gold) in stagflation if gold is trending up; each sized to 45% volatility, max 50%.
  * changes smaller than 10% of the account are skipped (fewer trades); the rest is cash (T-bills).
Never borrows: capital invested <= 100%; the leverage is inside the ETFs.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .base import Strategy


@dataclass(frozen=True)
class MacroTrendParams:
    asset: str = "TQQQ"
    index: str = "QQQ"
    target_vol: float = 0.45
    stag_scale: float = 0.5
    early: bool = True
    defense: bool = True
    band: float = 0.10
    cash_vehicle: str = "SHY"


@dataclass(frozen=True)
class MacroTrendVixParams(MacroTrendParams):
    vix_days: int = 91         # calendar days, the span of the NFCI vote it replaces


def regime_series(index: pd.DatetimeIndex, vix: pd.Series | None = None, vix_days: int = 91) -> pd.Series:
    """Macro quadrant per day (known at that close). Empty -> 'unknown' when FRED is unavailable / offline.

    With `vix`, the financial-conditions vote is the VIX's change over `vix_days` instead of the NFCI's."""
    if os.environ.get("QTS_OFFLINE"):
        return pd.Series("unknown", index=index)
    try:
        from ..macro_letf.data import macro
        from ..macro_letf.research import fred_features, macro_regime
        m = macro()
        if vix is None:
            f = fred_features(m)
        else:                                          # works without the NFCI too
            f = fred_features(m.assign(NFCI=np.nan))
            v = vix.dropna()
            v = v.reindex(v.index.union(f.index)).ffill().reindex(f.index)
            f["nfci_chg"] = v - v.shift(vix_days)
        mf = f.reindex(index, method="ffill")
        return macro_regime(mf).where(mf["cpi_accel"].notna(), "unknown")
    except Exception as e:
        print(f"[macro_letf] macro data unavailable ({e}); overlays off")
        return pd.Series("unknown", index=index)


class MacroTrendLETF(Strategy):
    def __init__(self, name: str, params: MacroTrendParams = MacroTrendParams(), description: str = ""):
        super().__init__(name, params, description)
        self.mp = params

    def prepare(self, ctx):
        p = self.mp
        ex = ctx.md.extra.close.reindex(ctx.dates) if ctx.md.extra is not None else pd.DataFrame(index=ctx.dates)
        bonds = ctx.md.bonds.close.reindex(ctx.dates)
        self.px = ex
        self.vol = np.log(ex).diff().rolling(20, min_periods=15).std() * np.sqrt(252)
        idx = bonds[p.index] if p.index in bonds else ex.get(p.asset)
        self.idx = idx
        self.up = idx > idx.rolling(200, min_periods=150).mean()
        self.m21 = idx / idx.shift(21) - 1
        tlt = bonds["TLT"] if "TLT" in bonds else ex.get("TMF")
        self.bond_up = tlt > tlt.rolling(200, min_periods=150).mean()
        ugl = ex["UGL"] if "UGL" in ex else None
        self.gold_up = (ugl > ugl.rolling(200, min_periods=150).mean()) if ugl is not None else \
            pd.Series(False, index=ctx.dates)
        self.regime = self._regime(ctx)

    def _regime(self, ctx) -> pd.Series:
        return regime_series(ctx.dates)

    def _vol(self, t, date):
        v = self.vol.at[date, t] if t in self.vol and date in self.vol.index else np.nan
        return max(float(v), 0.05) if np.isfinite(v) else 1.0

    def decide(self, date, nav, investable, w_now, reason):
        p = self.mp
        q = str(self.regime.get(date, "unknown"))
        full = min(1.0, p.target_vol / self._vol(p.asset, date))
        E, why = 0.0, []
        if bool(self.up.get(date, False)):
            E = full
            why.append(f"{p.index} above its 200-day average")
        elif p.early and q in ("deflation", "goldilocks") and float(self.m21.get(date, 0) or 0) > 0:
            E = 0.5 * full
            why.append(f"early re-entry ({q}, 1-month trend up)")
        else:
            why.append(f"{p.index} below its 200-day average")
        if q == "stagflation" and E > 0:
            E *= p.stag_scale
            why.append("stagflation: half size")
        tgt = {p.asset: E} if E > 0 else {}
        if p.defense and E < 0.5 * full:
            if q == "deflation" and bool(self.bond_up.get(date, False)) and "TMF" in self.px:
                tgt["TMF"] = min(0.5, p.target_vol / self._vol("TMF", date))
                why.append("defence: TMF (long bonds trending up)")
            if q == "stagflation" and bool(self.gold_up.get(date, False)) and "UGL" in self.px:
                tgt["UGL"] = min(0.5, p.target_vol / self._vol("UGL", date))
                why.append("defence: UGL (gold trending up)")
        cur = {a: float(x) for a, x in w_now.items() if x > 1e-6 and a != p.cash_vehicle}
        out = {}
        for a in set(tgt) | set(cur):                       # no-trade band
            t, c = tgt.get(a, 0.0), cur.get(a, 0.0)
            out[a] = c if (abs(t - c) < p.band and t > 0) else t
        s = sum(out.values())
        if s > 1:
            out = {a: x / s for a, x in out.items()}
        out = {a: x for a, x in out.items() if x > 1e-6}
        idle = 1.0 - sum(out.values())
        if idle > 1e-4:
            out[p.cash_vehicle] = idle
        return dict(date=str(date.date()), regime=q, reason=reason, why="; ".join(why), targets=out,
                    exposure=round(sum(x * {"TQQQ": 3, "TMF": 3, "UGL": 2}.get(a, 1) for a, x in out.items()
                                       if a != p.cash_vehicle), 3), macro_regime=q)


class MacroTrendVixLETF(MacroTrendLETF):
    """Same rules, but one growth vote asks whether the VIX fell over 13 weeks instead of the NFCI.

    The NFCI's history is re-estimated every week, so its backtests contain hindsight; the VIX is never revised
    (reports/macro_letf/NFCI_CHECK.md). Chosen after seeing that problem, so only its forward record counts."""

    def _regime(self, ctx) -> pd.Series:
        return regime_series(ctx.dates, ctx.md.context.close["^VIX"], self.mp.vix_days)
