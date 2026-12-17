"""Macro and cross-asset signals, all causal (a value at date t uses only data published by the close of t).

`macro_signals(md)` -> (raw DataFrame, z DataFrame, meta DataFrame[group, description])
    raw: economically meaningful units; z: expanding-window z-score since 1990 (min 2 years), clipped at +-4,
    so a signal is measured against everything known before it, never against the future.
`asset_signals(md)` -> dict name -> DataFrame(date x asset): time-series momentum, trend, volatility, reversal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import MacroData

GLOBAL_EQ = ["^SPX", "^N225", "^GDAXI", "^FTSE", "^KS11", "000001.SS", "^HSI"]


def zexp(x: pd.Series, min_periods: int = 504, clip: float = 4.0) -> pd.Series:
    m = x.expanding(min_periods).mean()
    s = x.expanding(min_periods).std()
    return ((x - m) / s.replace(0, np.nan)).clip(-clip, clip)


def _yoy(n):
    return lambda s: s.pct_change(n, fill_method=None) * 100


def _ann3m(n_per_year):
    k = n_per_year // 4
    return lambda s: ((s / s.shift(k)) ** (n_per_year / k) - 1) * 100


def _lchg(x: pd.Series, n: int) -> pd.Series:
    return np.log(x).diff(n)


def _rv(x: pd.Series, n: int) -> pd.Series:
    return np.log(x).diff().rolling(n, min_periods=int(n * 0.8)).std() * np.sqrt(252) * 100


def _buffett(md: MacroData) -> pd.Series:
    """Market value of US corporate equities / GDP, extended daily with the S&P 500 since the last known quarter."""
    from .catalog import FRED
    mv, gdp = md.fred_obs.get("NCBEILQ027S"), md.fred_obs.get("GDP")
    if mv is None or gdp is None:
        return pd.Series(np.nan, index=md.dates)
    q = pd.concat([mv / 1000.0, gdp], axis=1, keys=["mv", "gdp"]).dropna()
    ratio = q.mv / q.gdp
    spx = md.close["^SPX"].ffill()
    qend = ratio.index + pd.offsets.QuarterEnd(0)
    anchor = pd.Series(spx.reindex(spx.index.union(qend)).ffill().reindex(qend).to_numpy(), index=ratio.index)
    lag = max(FRED["NCBEILQ027S"][1], FRED["GDP"][1])
    from .data import pit
    r_known = pit(ratio, lag, md.dates)
    a_known = pit(anchor, lag, md.dates)
    return r_known * spx / a_known * 100


def macro_signals(md: MacroData):
    c = md.close
    F = md.fred
    sig: dict[str, pd.Series] = {}
    meta: dict[str, tuple[str, str]] = {}

    def add(name, group, desc, s):
        sig[name] = s.reindex(md.dates)
        meta[name] = (group, desc)

    # ---- US rates and policy
    dgs2, dgs10, dgs3m, dff = F("DGS2"), F("DGS10"), F("DGS3MO"), F("DFF")
    add("curve_10y3m", "rates_us", "10y-3m Treasury curve", F("T10Y3M"))
    add("curve_10y2y", "rates_us", "10y-2y Treasury curve", F("T10Y2Y"))
    add("curve_10y2y_chg60", "rates_us", "10y-2y curve, 3m change (steepening > 0)", F("T10Y2Y").diff(60))
    add("y10_chg60", "rates_us", "10y yield, 3m change", dgs10.diff(60))
    add("y2_chg60", "rates_us", "2y yield, 3m change (policy expectations)", dgs2.diff(60))
    add("real10", "rates_us", "10y real yield (TIPS)", F("DFII10"))
    add("real10_chg60", "rates_us", "10y real yield, 3m change", F("DFII10").diff(60))
    add("ff_minus_2y", "rates_us", "fed funds - 2y (cuts priced > 0)", dff - dgs2)
    add("ff_chg250", "rates_us", "fed funds, 1y change (tightening cycle)", dff.diff(250))
    add("y30_minus_10", "rates_us", "30y - 10y (term premium proxy)", F("DGS30") - dgs10)

    # ---- inflation
    add("breakeven10", "inflation", "10y breakeven inflation", F("T10YIE"))
    add("breakeven10_chg60", "inflation", "10y breakeven, 3m change", F("T10YIE").diff(60))
    add("fwd5y5y", "inflation", "5y5y forward inflation", F("T5YIFR"))
    add("cpi_yoy", "inflation", "CPI yoy %", F("CPIAUCSL", _yoy(12)))
    add("core_cpi_accel", "inflation", "core CPI 3m annualised - yoy (acceleration)",
        F("CPILFESL", lambda s: _ann3m(12)(s) - _yoy(12)(s)))
    add("ppi_yoy", "inflation", "PPI all commodities yoy %", F("PPIACO", _yoy(12)))

    # ---- credit
    baa = F("BAA10Y")
    add("baa_spread", "credit", "Baa - 10y spread", baa)
    add("baa_spread_chg60", "credit", "Baa spread, 3m change", baa.diff(60))
    add("quality_spread", "credit", "Baa - Aaa (default risk premium)", baa - F("AAA10Y"))
    add("hy_vs_ief_mom60", "credit", "high yield vs Treasuries, 3m relative return", _lchg(c["HYG"] / c["IEF"], 60))
    add("ig_vs_ief_mom60", "credit", "investment grade vs Treasuries, 3m relative return", _lchg(c["LQD"] / c["IEF"], 60))

    # ---- liquidity
    walcl, tga, rrp = F("WALCL"), F("WTREGEN"), F("RRPONTSYD")
    net_liq = walcl / 1000 - tga - rrp.fillna(0)
    add("net_liq_chg13w", "liquidity", "Fed net liquidity (assets - TGA - RRP), 13w % change", net_liq.pct_change(63, fill_method=None) * 100)
    add("net_liq_chg52w", "liquidity", "Fed net liquidity, 52w % change", net_liq.pct_change(252, fill_method=None) * 100)
    add("fed_assets_yoy", "liquidity", "Fed balance sheet yoy %", walcl.pct_change(252, fill_method=None) * 100)
    add("m2_yoy", "liquidity", "M2 yoy %", F("M2SL", _yoy(12)))
    add("m2_accel", "liquidity", "M2 yoy - yoy 6m earlier", F("M2SL", lambda s: _yoy(12)(s).diff(6)))
    add("real_m2_yoy", "liquidity", "M2 yoy - CPI yoy", sig["m2_yoy"] - sig["cpi_yoy"])
    add("base_yoy", "liquidity", "monetary base yoy %", F("BOGMBASE", _yoy(12)))
    add("nfci", "liquidity", "Chicago Fed financial conditions (tight > 0)", F("NFCI"))
    add("nfci_chg13w", "liquidity", "NFCI, 13w change", F("NFCI", lambda s: s.diff(13)))
    add("anfci", "liquidity", "adjusted NFCI", F("ANFCI"))
    add("stress", "liquidity", "St. Louis Fed financial stress", F("STLFSI4"))
    add("btc_mom60", "liquidity", "bitcoin 3m log return (speculative liquidity)", _lchg(c["BTC-USD"], 60))

    # ---- FX and carry (yen carry trade, rate differentials)
    jp3m, jp10 = F("IR3TIB01JPM156N"), F("IRLTLT01JPM156N")
    usdjpy = c["USDJPY=X"]
    add("carry_usjp_3m", "fx_carry", "US 3m - Japan 3m rate (yen carry)", dgs3m - jp3m)
    add("carry_usjp_10y", "fx_carry", "US 10y - Japan 10y", dgs10 - jp10)
    add("carry_usjp_chg120", "fx_carry", "US-Japan 10y differential, 6m change (carry narrowing < 0)",
        (dgs10 - jp10).diff(120))
    add("carry_to_vol_usdjpy", "fx_carry", "US-Japan 3m differential / USDJPY 60d vol",
        (dgs3m - jp3m) / _rv(usdjpy, 60))
    add("usdjpy_mom60", "fx_carry", "USD/JPY 3m log change", _lchg(usdjpy, 60))
    add("usdjpy_mom250", "fx_carry", "USD/JPY 1y log change", _lchg(usdjpy, 250))
    add("usdjpy_rv20", "fx_carry", "USD/JPY 20d realised vol (unwind risk)", _rv(usdjpy, 20))
    add("audjpy_mom20", "fx_carry", "AUD/JPY 1m log change (carry risk appetite)", _lchg(c["AUDJPY=X"], 20))
    add("audjpy_dd60", "fx_carry", "AUD/JPY drawdown from 60d high (carry unwind)",
        c["AUDJPY=X"] / c["AUDJPY=X"].rolling(60, min_periods=40).max() - 1)
    add("mxnjpy_mom60", "fx_carry", "MXN/JPY 3m log change (high-yield carry)", _lchg(c["MXNJPY=X"], 60))
    add("carry_usde_10y", "fx_carry", "US 10y - Germany 10y", dgs10 - F("IRLTLT01DEM156N"))
    add("carry_usde_3m", "fx_carry", "US 3m - Germany 3m", dgs3m - F("IR3TIB01DEM156N"))
    add("carry_usuk_10y", "fx_carry", "US 10y - UK 10y", dgs10 - F("IRLTLT01GBM156N"))
    add("carry_uskr_10y", "fx_carry", "US 10y - Korea 10y", dgs10 - F("IRLTLT01KRM156N"))
    add("carry_uskr_3m", "fx_carry", "US 3m - Korea 3m", dgs3m - F("IR3TIB01KRM156N"))
    add("carry_uscn_3m", "fx_carry", "US 3m - China 3m", dgs3m - F("IR3TIB01CNM156N"))
    add("dxy_mom60", "fx_carry", "dollar index 3m log change", _lchg(c["DX-Y.NYB"], 60))
    add("dxy_mom250", "fx_carry", "dollar index 1y log change", _lchg(c["DX-Y.NYB"], 250))
    add("usdkrw_mom60", "fx_carry", "USD/KRW 3m log change (Asia stress)", _lchg(c["USDKRW=X"], 60))
    add("usdcny_mom60", "fx_carry", "USD/CNY 3m log change (yuan devaluation)", _lchg(c["USDCNY=X"], 60))

    # ---- commodities
    add("oil_mom60", "commodities", "WTI 3m log change", _lchg(c["CL=F"], 60))
    add("oil_mom250", "commodities", "WTI 1y log change", _lchg(c["CL=F"], 250))
    cu_au = c["HG=F"] / c["GC=F"]
    add("copper_gold", "commodities", "copper / gold (growth vs fear)", np.log(cu_au))
    add("copper_gold_chg60", "commodities", "copper / gold, 3m log change", _lchg(cu_au, 60))
    add("gold_mom60", "commodities", "gold 3m log change", _lchg(c["GC=F"], 60))
    add("silver_gold_chg60", "commodities", "silver / gold, 3m log change", _lchg(c["SI=F"] / c["GC=F"], 60))

    # ---- valuation and global equity
    buff = _buffett(md)
    add("buffett", "valuation", "Buffett indicator: US equity market value / GDP %", buff)
    add("buffett_chg250", "valuation", "Buffett indicator, 1y change", buff.diff(250))
    spx = c["^SPX"]
    add("spx_trend200", "equity_global", "S&P 500 vs 200d average (log)", np.log(spx / spx.rolling(200).mean()))
    add("spx_dd250", "equity_global", "S&P 500 drawdown from 1y high", spx / spx.rolling(250, min_periods=200).max() - 1)
    add("spx_mom250", "equity_global", "S&P 500 1y log return", _lchg(spx, 250))
    above = pd.concat([(c[t] > c[t].rolling(200, min_periods=150).mean()).astype(float).where(c[t].notna())
                       for t in GLOBAL_EQ], axis=1)
    add("global_breadth", "equity_global", "share of 7 world indices above their 200d average", above.mean(axis=1))
    asia = pd.concat([_lchg(c[t], 60) for t in ["^KS11", "^HSI", "000001.SS"]], axis=1).mean(axis=1)
    add("asia_vs_us_mom60", "equity_global", "Asia (KOSPI, HSI, Shanghai) vs S&P 500, 3m", asia - _lchg(spx, 60))
    add("japan_vs_us_mom60", "equity_global", "Nikkei vs S&P 500, 3m", _lchg(c["^N225"], 60) - _lchg(spx, 60))
    add("europe_vs_us_mom60", "equity_global", "DAX+FTSE vs S&P 500, 3m",
        (_lchg(c["^GDAXI"], 60) + _lchg(c["^FTSE"], 60)) / 2 - _lchg(spx, 60))
    add("kospi_mom60", "equity_global", "KOSPI 3m log return (global cycle bellwether)", _lchg(c["^KS11"], 60))

    # ---- leading indicators and activity
    add("cfnai_ma3", "leading", "Chicago Fed activity index, 3m average", F("CFNAI", lambda s: s.rolling(3).mean()))
    add("permits_yoy", "leading", "building permits yoy %", F("PERMIT", _yoy(12)))
    add("housing_starts_yoy", "leading", "housing starts yoy %", F("HOUST", _yoy(12)))
    add("claims_yoy", "leading", "initial claims (4w avg) yoy % (rising = weakening)",
        F("ICSA", lambda s: s.rolling(4).mean().pct_change(52, fill_method=None) * 100))
    add("claims_chg13w", "leading", "initial claims (4w avg), 13w % change",
        F("ICSA", lambda s: s.rolling(4).mean().pct_change(13, fill_method=None) * 100))
    add("sentiment", "leading", "Michigan consumer sentiment", F("UMCSENT"))
    add("sentiment_chg6m", "leading", "consumer sentiment, 6m change", F("UMCSENT", lambda s: s.diff(6)))
    add("oecd_cli", "leading", "OECD leading indicator, US (100 = trend)", F("USALOLITOAASTSAM"))
    add("oecd_cli_chg3m", "leading", "OECD leading indicator, 3m change", F("USALOLITOAASTSAM", lambda s: s.diff(3)))
    add("philly_mfg", "leading", "Philadelphia Fed manufacturing activity", F("GACDFSA066MSFRBPHI"))
    exp = {k: F(k, _yoy(12)) for k in ("XTEXVA01KRM667S", "XTEXVA01CNM667S", "XTEXVA01JPM667S")}
    add("exports_kr_yoy", "leading", "Korea exports yoy % (global trade bellwether)", exp["XTEXVA01KRM667S"])
    add("exports_asia_yoy", "leading", "Korea+China+Japan exports yoy %, average", pd.concat(exp, axis=1).mean(axis=1))
    add("sahm", "labour", "Sahm recession rule (real time)", F("SAHMREALTIME"))
    add("unrate_chg12m", "labour", "unemployment rate, 12m change", F("UNRATE", lambda s: s.diff(12)))
    add("payrolls_3m_ann", "labour", "payrolls, 3m annualised growth %", F("PAYEMS", _ann3m(12)))

    # ---- volatility and options
    vix = c["^VIX"]
    spx_rv20 = _rv(spx, 20)
    add("vix", "vol", "VIX (log)", np.log(vix))
    add("vix_chg20", "vol", "VIX, 1m log change", _lchg(vix, 20))
    add("vix_term", "vol", "VIX / VIX3M (backwardation > 1 = stress)", vix / c["^VIX3M"])
    add("vrp", "vol", "variance risk premium: VIX - 20d realised S&P vol", vix - spx_rv20)
    add("move", "vol", "MOVE Treasury vol (log)", np.log(c["^MOVE"]))
    add("move_chg60", "vol", "MOVE, 3m log change", _lchg(c["^MOVE"], 60))
    add("vvix", "vol", "vol of VIX (log)", np.log(c["^VVIX"]))
    add("skew", "vol", "CBOE SKEW (tail-hedging demand)", c["^SKEW"])
    add("vxn_minus_vix", "vol", "Nasdaq-100 vol - S&P vol (tech stress)", c["^VXN"] - vix)
    add("ovx", "vol", "oil vol (log)", np.log(c["^OVX"]))
    add("spx_rv20", "vol", "S&P 500 20d realised vol", spx_rv20)

    raw = pd.DataFrame(sig).replace([np.inf, -np.inf], np.nan)
    z = raw.apply(zexp)
    meta_df = pd.DataFrame(meta, index=["group", "description"]).T
    return raw, z, meta_df


def asset_signals(md: MacroData) -> dict[str, pd.DataFrame]:
    c = md.close[md.assets]
    lc = np.log(c)
    r = lc.diff()
    return {
        "mom12_1": (lc.shift(21) - lc.shift(252)),
        "mom3": lc - lc.shift(63),
        "trend200": lc - np.log(c.rolling(200, min_periods=150).mean()),
        "vol60": r.rolling(60, min_periods=40).std() * np.sqrt(252),
        "rev5": -(lc - lc.shift(5)),
    }
