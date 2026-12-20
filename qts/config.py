"""Central configuration. All knobs are fixed a priori (no backtest tuning)."""
from __future__ import annotations

from dataclasses import dataclass, field
import os
import sys
from pathlib import Path

# Data root: the repo when run from source; ~/QTS for the packaged executable. Override with QTS_HOME.
_default_root = (Path.home() / "QTS") if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent
ROOT = Path(os.environ.get("QTS_HOME", _default_root))
CACHE_DIR = ROOT / ".cache"
MODELS_DIR = ROOT / "models"
PAPER_DIR = ROOT / "paper"
REPORTS_DIR = ROOT / "reports"


def user_env(name: str) -> str:
    """An environment variable, or on Windows the value saved with `setx` after this process started
    (HKCU\\Environment), so windows opened before `setx` (dashboard, autopilot) still see it."""
    v = os.environ.get(name, "").strip()
    if not v and sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                v = str(winreg.QueryValueEx(k, name)[0]).strip()
        except OSError:
            v = ""
    return v


# contact / API settings read by SEC EDGAR clients and the optional AI summaries
for _n in ("SEC_USER_AGENT", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
    if not os.environ.get(_n) and user_env(_n):
        os.environ[_n] = user_env(_n)


@dataclass(frozen=True)
class RegimeBand:
    equity: float
    bond: float
    cash: float
    beta_growth: float      # growth-boost multiplier on Psi
    lambda_tail: float      # CVaR penalty
    lambda_cov: float       # variance penalty
    theta_boost: float      # weight-cap expansion for convex leaders
    drip_reinvest: bool     # True: reinvest dividends; False: keep as dry powder


REGIMES = ("bull", "transition", "shock")


@dataclass
class Config:
    # ---- data ----
    start: str = "2010-01-01"
    benchmarks: tuple = ("SPY", "QQQ", "IEF")
    context_tickers: tuple = ("SPY", "QQQ", "^VIX", "^VIX3M", "HYG", "IEF")
    bond_tickers: tuple = ("SHY", "IEF", "TLT", "LQD")
    fund_tickers: tuple = ("SHY", "IEF", "TLT", "LQD", "SPY", "QQQ")   # tradable ETFs (bonds + index funds)
    fred_series: tuple = ("T10Y2Y", "DGS10")

    # ---- labels / model ----
    horizon: int = 20               # forward return horizon (trading days)
    embargo: int = 5                # embargo after each test fold (days)
    retrain_every: int = 63         # quarterly retraining
    min_train_days: int = 750       # ~3 years before first prediction
    n_deciles: int = 10
    lgbm_params: dict = field(default_factory=lambda: dict(
        objective="multiclass", num_class=10, learning_rate=0.03,
        num_leaves=15, min_data_in_leaf=400, feature_fraction=0.7,
        bagging_fraction=0.7, bagging_freq=1, lambda_l2=10.0,
        num_boost_round=300, verbose=-1, num_threads=int(os.environ.get("QTS_THREADS", 4)), seed=7))

    # ---- portfolio ----
    rebalance_every: int = 5        # weekly
    w_max_base: float = 0.05
    w_max_boosted: float = 0.10
    p_top_threshold: float = 0.30   # p9 + p10 needed to expand cap
    tau_G: float = 1.0              # convexity threshold in Psi
    kappa_align: float = 0.5        # exp(kappa * A) amplification
    n_candidates: int = 40          # Tier-3 funnel: optimise over the top-K by alpha
    psi_scale: float = 0.05         # growth boost in units of sigma_h
    min_trade_frac: float = 0.005   # skip trades smaller than 0.5% NAV
    turnover_aversion: float = 5.0  # multiplies trade cost in the objective (alpha horizon > rebalance period)

    # ---- costs ----
    commission_bps: float = 0.0     # zero-commission broker
    half_spread_bps: float = 2.0    # large-cap liquid names
    half_spread_bps_small: float = 8.0   # names with ADV < $50M
    impact_eta: float = 0.1         # sqrt-impact coefficient
    nav0: float = 100_000.0

    # ---- risk ----
    aci_target: float = 0.20        # 80% interval
    aci_eta: float = 0.01
    hard_stop_daily_dd: float = 0.06   # one-day NAV loss that forces de-risk

    regime_bands: dict = field(default_factory=lambda: {
        #                    equity bond  cash  b_grow l_tail l_cov theta  drip
        "bull":       RegimeBand(0.95, 0.00, 0.05, 1.0, 0.10, 1.0, 1.0, True),
        "transition": RegimeBand(0.50, 0.35, 0.15, 0.5, 0.30, 2.0, 0.5, True),
        "shock":      RegimeBand(0.10, 0.55, 0.35, 0.0, 1.00, 4.0, 0.0, False),
    })
    # hysteresis: days of calmer signals required before stepping down risk-level
    regime_calm_days: int = 5
    # max equity-sleeve beta to SPY (sum w_i*beta_i <= cap * equity budget). Added after the
    # first full backtest revealed high-beta concentration in 2022 (disclosed in reports).
    beta_cap: dict = field(default_factory=lambda: {"bull": 1.15, "transition": 0.9, "shock": 0.7})


CFG = Config()
