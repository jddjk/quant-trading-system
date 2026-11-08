# Review of "Quantitative Trading System Plan v3.0" and the revised MVP design

This document critiques the v3.0 plan, lists the changes made for the
implementation in this repository, and explains why. The goal of the
MVP is to **test the core hypothesis cheaply and honestly** before paying
for intraday data, GPUs and news feeds:

> *Can a decile-distribution forecast + regime-adaptive allocation beat
> SPY / QQQ / 60-40 on a risk-adjusted, net-of-cost basis, out of sample?*

---

## 1. What is strong in the plan (kept)

| Idea | Why it is good | Status in MVP |
|---|---|---|
| Distributional output (10 deciles) instead of a point forecast | Lets you compute expected return, tail risk and upside convexity from one model | **Kept** (LightGBM multiclass on cross-sectional deciles) |
| Purged + embargoed walk-forward, CPCV | The single most important defence against leakage with overlapping labels | **Kept** (`qts/validation.py`) |
| Regime-dependent equity/bond/cash bands, SHY vs TLT choice | Risk management matters more than alpha for drawdowns | **Kept** (with changed bands, see §3) |
| BOCPD + distribution-shift (Mahalanobis) detectors | Principled, cheap, online | **Kept** (`qts/regime/`) |
| ACI interval calibration feeding risk scaling | Cheap, theoretically grounded | **Kept** (light version, `qts/model/aci.py`) |
| Costs inside the objective (spread + √impact) | Prevents churning | **Kept** |
| Exit gates vs SPY/QQQ/60-40 on Sharpe, Calmar, MDD | Correct benchmarks | **Kept + strengthened** (see §4) |
| Abstract provider interfaces | Swap Yahoo → Polygon later without rewrites | **Kept** (`BaseDataProvider`) |

## 2. Problems found (and fixes)

### 2.1 Scope / sequencing risk (biggest issue)
The plan has six stages, each a multi-month institutional project
(4,000-ticker tick ingestion, TensorRT, GATv2, FinBERT, 13F parsing…).
It is possible to finish Stage 1–2 engineering and only then discover the
signal has no edge. **Fix:** build the thinnest end-to-end vertical slice
(data → features → decile model → regime → optimizer → backtest →
*forward paper trading*), measure, and only add complexity that is shown
to improve out-of-sample results.

### 2.2 Intraday 1m–60m resolutions are not justified for this strategy
* Free data gives only ~7 days of 1m and ~60 days of intraday history:
  you cannot train or backtest on it without paid feeds (Polygon/Databento,
  ~$200–$2,000+/month).
* The portfolio optimizer, regime engine and 13F signals operate on
  daily-to-quarterly horizons. Minute-level entry timing typically saves a
  few basis points per trade, which is smaller than model error.
* Latency targets (<10 ms, TensorRT 15–30 ms) are irrelevant for a
  weekly-rebalanced portfolio.

**Fix:** MVP uses **daily + weekly** resolutions (multi-timeframe alignment
score built from daily and weekly EMAs). Intraday is a later, optional
execution-layer improvement (Stage 5), not an alpha input.

### 2.3 Rejecting tree models in favour of a TSFM is premature
On low-SNR cross-sectional equity data, gradient-boosted trees on
well-normalised features are a very strong, hard-to-beat baseline, train in
seconds and are easy to debug. Foundation models (Chronos, Moirai,
PatchTST) are pre-trained mostly on non-financial series; their edge on
stock returns is unproven. **Fix:** LightGBM decile classifier is the
baseline; a TSFM must *beat it out-of-sample* to be adopted. The model
interface (`DecileModel.fit/predict_proba`) makes this a drop-in swap.

### 2.4 Mathematical inconsistencies
1. **μ̂ = Σ p_k · q̂(τ_k) double-counts.** If q̂(τ_k) are *conditional
   quantiles* of the stock's own predictive distribution, each already has
   probability 1/10 by construction, so weighting them by another set of
   probabilities p_k is not a valid expectation. You must choose one:
   * (a) **classification over fixed bins** → p_k with bin representative
     values r̄_k (training-set conditional mean of bin k), or
   * (b) **quantile regression** → μ̂ ≈ (1/10)·Σ q̂(τ_k).

   **Fix:** the MVP uses (a). Labels are cross-sectional deciles of
   *volatility-scaled* forward excess return; r̄_k and bin edges are learned
   on the training window; returns are re-scaled by each stock's
   volatility: q̂_{i,k} = σ_{i,h} · z̄_k.
2. **"CVaR_0.2" as written is not CVaR.**
   −(p₁q₁+p₂q₂)/(p₁+p₂) is the mean *given deciles 1–2*, whatever their
   total mass. If p₁+p₂ = 0.05 it is a 5% tail; if 0.4, a 40% tail.
   **Fix:** compute true CVaR₀.₂ of the predictive mixture: the average of
   the worst 20% of probability mass (`qts/portfolio/scoring.py`).
3. **Leveraged-ETF drag** 0.5·L(L−1)σ² is fine for daily-rebalanced ETFs,
   but σ must be the *underlying's* variance, and the term must be scaled to
   the horizon. MVP excludes leveraged ETFs (they also complicate the
   regime "liquidate 2x/3x" rule); the formula is implemented for later use.
4. **G_{i,t} with exp(κ·A)** is unbounded and its ratio blows up when the
   downside mass → 0. **Fix:** denominator floored, G clipped, and the
   boost Ψ goes through softplus as planned.
5. **Cash 10–15% in Bull regime** guarantees underperforming SPY in long
   bull markets (≈1%/yr drag in a 10%/yr market). **Fix:** Bull band
   95/0/5 by default (configurable back to the plan's 70–85%).

### 2.5 Data realities
* **Survivorship / hindsight bias.** A universe chosen *today* (e.g. IONQ,
  RKLB, NVDA as "themes") inflates any backtest. Point-in-time constituent
  data costs money. **Fix:** (1) report an **equal-weight-universe
  benchmark** — alpha vs. that benchmark isolates model skill from
  universe selection; (2) treat the **forward paper-trading track record**
  as the real test (no hindsight possible).
* **13F**: filed up to 45 days after quarter-end, long-only, excludes
  shorts/derivatives, and quant funds (Renaissance, Citadel) hold thousands
  of names for reasons invisible in 13F. Expected value is low relative to
  parsing cost. **Deferred** to after the MVP proves edge; interface slot
  reserved (`context` features).
* **ICE high-yield OAS on FRED is now limited to 3 years** of history, so
  it cannot be backtested. **Fix:** credit stress proxied by HYG/IEF
  relative performance (history from 2007).
* **News/FinBERT/Benzinga**: paid, and the "black swan" use case is
  already well captured by VIX level and VIX/VIX3M backwardation, which are
  free and backtestable. **Deferred.**

### 2.6 Overfitting the many knobs
The plan has dozens of hyper-parameters (λ_cov, λ_tail, β_growth, θ_boost,
τ_G, κ, γ_13F, p_th, regime thresholds…). With ~10 years of weekly
rebalances, tuning all of them on the backtest is a near-certain way to
produce a beautiful backtest and a disappointing live result.
**Fix:** sensible fixed defaults, chosen *a priori* and documented in
`qts/config.py`; no grid search in the MVP. If you tune later, report the
number of trials and use a deflated Sharpe ratio.

### 2.7 Exit gates need statistical teeth
"Outperform SPY in Sharpe" over one backtest is not enough: the standard
error of an annual Sharpe estimate over 10 years is ≈0.3. **Added gates:**
* Out-of-sample IC (Spearman) > 0 with t-stat > 2.
* Decile monotonicity of realised returns by predicted decile.
* Alpha vs **equal-weight universe**, not only vs SPY.
* **≥ 6 months of forward paper trading** with tracking to the backtest
  before any real capital, then micro-lots.

## 3. Revised MVP architecture (implemented)

```
Yahoo Finance (daily OHLCV, dividends, VIX, VIX3M) + FRED (T10Y2Y, DGS10)
        │  BaseDataProvider plugins, parquet cache
        ▼
Features (causal only): EMA ribbon distance/ATR, MACD hist + slope + accel,
ADX & DI spread, RSI, BB %B / bandwidth, TTM squeeze, Keltner, RVOL, OBV slope,
MFI, CMF, 52w-high proximity, momentum 1/3/6/12m, Hurst, RS vs QQQ and vs
theme group, intra-group z-score, daily+weekly multi-timeframe alignment A_i,t.
All cross-sectionally rank-normalised to [-1,1] (RevIN analogue).
        ▼
Decile model: LightGBM multiclass (10 classes = cross-sectional deciles of
vol-scaled 20-day forward excess return). Purged + embargoed walk-forward,
retrained quarterly on an expanding window.
        ▼
Scoring: μ̂ (bin-mean expectation), true CVaR₀.₂, convexity G, boost Ψ,
dynamic weight cap.
        ▼
Regime engine: SPY trend, realised vol, VIX, VIX/VIX3M, HYG/IEF credit,
10y yield shock, BOCPD changepoint prob, Mahalanobis shift score →
{Bull, Transition, Shock} + soft probabilities, with hysteresis.
        ▼
Convex optimizer (cvxpy): max α̃ᵀw − λ_cov wᵀΣw − λ_tail CVaRᵀw − cost(Δw)
within regime equity band; bond sleeve SHY/IEF/TLT/LQD by rate-shock rule;
cash remainder. ACI widens risk penalty after interval misses.
        ▼
Event-driven engine (same code for backtest and paper trading):
decide at close t → fill at open t+1, spread + √impact costs, dividends
(DRIP rule by regime), splits, hard-stop watchdog.
        ▼
Forward paper trading on GitHub Actions every US trading day, committing a
ledger + REPORT.md comparing against SPY, QQQ, 60/40, EW-universe.
```

## 4. Roadmap after the MVP (re-ordered stage gates)

1. **Now:** MVP backtest + forward paper trading (this repo).
2. **After ≥ 6 months paper:** if gates pass, connect a broker paper account
   (Alpaca) through the `Broker` interface; compare simulated vs broker
   fills (slippage gate).
3. Add candidate signals one at a time, each must improve OOS IC:
   point-in-time fundamentals, 13F/Form-4 conviction, news sentiment.
4. Try a TSFM/LoRA backbone *against* the LightGBM baseline.
5. Intraday execution (TWAP/VWAP) only if trade sizes make impact matter.
6. Real money in micro-lots; scale only with live evidence.
