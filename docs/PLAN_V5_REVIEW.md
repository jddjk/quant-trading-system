# Review of Plan v5.0 ("High-Sharpe Mechanical Scalping")

v5 proposes three intraday scalping engines and a Kelly meta-allocator, targeting **50%+ per year,
Sharpe > 3.5, max drawdown < 6%**. This review checks the math, then each engine's feasibility for a retail
account, and describes the realistic version that was implemented and tested (`reports/V5_AND_DEEP.md`).

## 1. The headline math

| Claim | Check |
|---|---|
| E[R] = 0.62 x 3.2 - 0.38 - 0.18 = +1.42R per trade | The inputs are **assumed, not measured**. A 62% win rate *and* a 3.2:1 payoff is a profit factor of ~5.2. Published intraday strategies that survive costs typically run 1.05-1.3. |
| "1-tick stop" with IOC entry at the ask | Crossing a 1-tick spread puts the position at **-1R immediately** if the bid does not move. Slippage of 0.18R is inconsistent with a 1-tick stop. |
| Inter-strategy correlation 0.01-0.03 | Intraday strategies on the same names share the market's microstructure regime (volatility, liquidity). Correlations jump in stress, which is exactly when they matter. |
| "40% haircut still gives Sharpe > 3.5" | **Internally inconsistent.** Sharpe scales with the mean: 0.165% / 0.931% x sqrt(252) = **2.8**, not > 3.5. |
| MDD < 6% with 50% CAGR | Only possible if the Sharpe were truly ~4, which no evidence supports here. |

## 2. Engine by engine

### Strategy 1: Hawkes queue depletion + Levy area (3-180 s)
* **Data:** needs full-depth order-book (L2/L3) history. Not available free; Databento/Polygon cost hundreds of
  dollars a month, and no backtest is possible without it.
* **Latency:** the edge is predicting a best-ask depletion within 500 ms. Professional market makers see the same
  book with microsecond latency and co-location; retail order routing adds 10-100+ ms and often goes through
  wholesalers. **This is the HFT firms' home turf.**
* **Rules:** US pattern-day-trader rule (fewer than 4 day trades per 5 days below $25k); short side needs borrow.
* **Code note:** `d_levy = 0.5 * (prev_ofi_cum * dp - prev_p_norm * dofi)` uses *cumulative* levels, not
  window-relative ones. The area drifts with the path's starting point unless both are re-based to the window start.
* **Verdict:** not feasible for this account. **Realistic transfer:** the path-signature idea itself is sound, so
  a *daily* price-flow Levy area (signed area between the normalised price path and the signed-volume path over
  20 days) was added as a model feature (`qts/features/v5.py`).

### Strategy 2: 0DTE dealer gamma squeeze + multi-bar compression (5-60 min)
* **Data:** needs historical option open interest by strike/expiry (ORATS/CBOE, paid). Dealer positioning is not
  observable; the GEX sign convention is an assumption. 0DTE flow is concentrated in SPX/SPY/QQQ, not single stocks.
* **Formula note:** with kappa_hedge = 0.65 and the 0.8 cap, M_gamma <= 1/(1-0.52) = 2.08, not the stated [1, 5].
* **Verdict:** not testable now. **Realistic transfer:** a *daily* squeeze-release breakout (Bollinger inside
  Keltner for 3 of 5 days, release above the upper band, RVOL >= 1.5, above the 50-day average) with a 3xATR
  chandelier trailing stop and a 40-day time stop (`SqueezeBreakoutStrategy`). Separately, archiving daily option
  chains now would make a GEX study possible in a year.

### Strategy 3: Magnetic-Laplacian lead-lag + OU residual arbitrage (1-15 min)
* **The most realistic of the three.** Lead-lag across stocks (Hou 2007; Cohen & Frazzini 2008) and residual mean
  reversion (Avellaneda & Lee 2010) are documented at daily-to-weekly horizons. At 30 s-5 min among mega-caps
  they are arbitraged by HFT.
* **Math notes:** the AR(1)/OU calibration is correct. The "HJB optimal thresholds" are heuristic approximations,
  not a derivation, which is fine as long as they are treated as such. The code's state machine lacks position
  state (it can emit EXIT when flat). Market-neutral needs shorting.
* **Measured at daily frequency (this repo, 2016-2026):** lead-lag spread IC = 0.010 (5-day), residual reversal
  IC = 0.011. Real but weak (the main model's IC is 0.043).
* **Realistic transfer:** daily, long-only `LeadLagOUStrategy` (lag-1 lead-lag matrix re-estimated weekly,
  sin(2 pi q Theta) directed weights, OU z-score entries/exits, half-life time stop) **and** the same signals as
  model features.

### Section 5: Conformal-PID fractional-Kelly meta-allocator
* The binary-bet Kelly formula (p*b - q)/b fits fixed-size scalps with known payoffs. For **sleeves with continuous
  returns** the right form is the Merton/Thorp fraction f* = mu / sigma^2. That is what was implemented, at
  quarter-Kelly, with per-sleeve caps.
* Shift damping gamma = gamma_max x exp(-kappa x max(0, D_shift - tau)) was implemented as specified (D_shift =
  Mahalanobis / 99% chi-square), plus the drawdown circuit breaker (daily version), each as a switchable variant.
* Caution from `reports/DIAGNOSTICS.md`: de-risking on shift signals cost return in 2016-2026. Both variants were
  therefore tested side by side.

## 3. Bottom line

The engines that are realistic for this account are the **daily** versions of strategy 3 (and 2), plus the
meta-allocation idea. A Sharpe of 3.5 and 50%/yr is not a credible target for a retail long-only book. The
realistic goal set for this round was **a modest Sharpe improvement through shift-aware sizing and orthogonal
sleeves**. Results are in `reports/V5_AND_DEEP.md`.
