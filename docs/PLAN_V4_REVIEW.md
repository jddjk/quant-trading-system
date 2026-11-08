# Review of Plan v4.0 ("Next-Gen Frontier Edition")

v4 proposes six upgrades. They are judged here against three questions:
**(1) can it be built and back-tested with data we can actually get, (2) does it address a
weakness the v1 backtest actually showed, and (3) is the math sound?**

The v1 backtest's main failure was **high-beta concentration** (2022: -12% in a quarter where
SPY fell 4.6% while the strategy was only 57% invested) and **failure to beat the
equal-weight universe**. Upgrades that attack those problems come first.

## Verdict per upgrade

| # | Upgrade | Data needed | Addresses v1 weakness? | Status |
|---|---|---|---|---|
| 5b | **IPCA residual-return target** | daily prices (have) | **Yes**: removes beta/size/momentum factor exposure from the target | **Implemented** in `v2_residual_robust` |
| 4a | **Gerber + Marchenko-Pastur RMT covariance** | daily prices | Yes: more stable risk model, fewer spurious correlations | **Implemented** (`covariance="gerber_rmt"`) |
| 4b | **Wasserstein DRO penalty scaled by D_shift** | regime engine (have) | Yes: de-concentrates when the market regime shifts | **Implemented** (`wdro_eps`) |
| 3a | **Conformal PID calibration** | model outputs | Partly: smoother risk scaling than ACI | **Implemented** (`calibrator="conformal_pid"`) |
| 2 | Magnetic-Laplacian GNN + dynamic hypergraph | daily OK; needs PyTorch | Maybe: lead-lag between leaders/laggards | Deferred: test the cheap version first (lead-lag features into LightGBM) |
| 1 | Mamba-2 / TimeXer + rough-path log-signatures | **tick + L2 data** (paid), GPU | No evidence yet | Deferred until a neural model beats LightGBM on daily data |
| 3b | Test-time training, continual backprop | neural backbone | n/a for tree models | Deferred (depends on #1) |
| 4c | End-to-end cvxpylayers (decision-focused) | as above | Possibly, but notoriously unstable | Deferred |
| 5a | Options dealer GEX / vanna / charm | **historical option open interest** (paid: ORATS, CBOE, Polygon options) | Unknown | Deferred: free sources only give today's chain, so it cannot be back-tested. Could start *collecting* daily snapshots now |
| 6 | Hawkes + CQL offline-RL execution | **L2 order-book logs** (Databento, paid) | No | Not worth it at this account size (see below) |

## Math and design notes

1. **WDRO dual.** For a loss that is linear in returns and a type-1 Wasserstein ball with
   l2 ground cost, the worst case is exactly `E[w'r] - eps * ||w||_2` (Kantorovich-Rubinstein /
   Lipschitz argument). The plan's form is right for the linear alpha term. The CVaR term is
   not linear, so the "exact" claim does not cover it; treating CVaR separately (as implemented) is
   a reasonable approximation. The plan's "p = 2" wording mixes this with the type-2 ball, whose dual
   has a different (quadratic) form.
2. **Conformal PID.** Sound (Angelopoulos et al. 2023). Note `tan` saturation can explode if
   the integral term is not clamped; the implementation clamps at |x| <= 1.5 rad and bounds the
   offset to [0, 2] sigma.
3. **IPCA.** Correct as specified. Two practical cautions are handled: (a) Gamma must be fit on the
   training window only (otherwise label leakage); (b) characteristics are cross-sectionally
   rank-normalised, as in Kelly-Pruitt-Su. Residual deciles make the model pick stock-specific
   winners; *market* exposure is then controlled separately by the regime bands and beta cap.
4. **GEX sign convention.** `GEX = OI_call*Gamma - OI_put*Gamma` assumes dealers are long calls
   and short puts. That is a market convention, not an observable fact. Dealer positioning is
   unknown from public OI, so treat GEX as a noisy proxy.
5. **Magnetic Laplacian.** Θ must be skew-symmetric for H to be Hermitian. Correlation-difference
   lead-lag and Lévy area are both antisymmetric, so this holds, *provided the same tanh/threshold
   is applied symmetrically*. Thresholding `|Θ_ij| > τ` is symmetric, so this is OK.
6. **Hawkes/CQL economics.** With $100k and 20 positions, a typical rebalance trade is $2-5k in
   mega-caps whose spread is about 1 bp. A 20% shortfall reduction saves about 0.2 bp per trade,
   roughly $10 per year. The engineering cost is months. Revisit above $10M AUM.
7. **Latency gates** (<25 ms, <50 ms) are irrelevant for a strategy that rebalances weekly at the
   open. Dropping them removes most of the infrastructure cost.

## How v2 relates to v1

v1 keeps running unchanged (frozen by fingerprint and golden tests). v2 is a *separate* strategy
with its own paper account, so the two can be compared live on identical data. Baselines
(`base_momentum_12_1`, `base_regime_qqq`) show whether the ML model and the regime engine each
add value. See `reports/COMPARE.md` for the backtest comparison and `paper/LEADERBOARD.md`
for the live one.

## Suggested next experiments (each as a NEW strategy name)

1. `v2b_*`: v2 with lead-lag features (cheap proxy for the magnetic-Laplacian idea).
2. `v2c_*`: v2 with point-in-time fundamentals (needs a fundamentals provider).
3. Start archiving daily option-chain snapshots now, so GEX can be tested in a year.
4. A PyTorch sequence model as a `DecileModel` replacement; adopt only if it beats LightGBM OOS.
