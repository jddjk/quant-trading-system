# Live paper-trading report

**Account start:** 2026-11-06 with $100,000 (simulated) &nbsp;|&nbsp; **Last update:** 2026-11-06
&nbsp;|&nbsp; **Trading days:** 1

**NAV: $100,000.00 (+0.00%)** &nbsp; Cash $100,000.00

Fills are simulated at the next day's official open with spread + impact costs, using
real (unadjusted) prices with dividends and splits applied. Nothing here was back-filled:
each row was produced by the scheduled run on that day (see the git history).

![equity](equity.png)

## Performance vs benchmarks (same period)

_Needs at least 3 trading days._

> A meaningful verdict needs **at least 6-12 months** of data. Before that, differences are
> mostly noise (one-year Sharpe standard error is about 1.0).

## Current regime: **TRANSITION**

* Triggers: VIX > 25; VIX term inversion; BOCPD changepoint + falling market
* VIX 25.6, VIX/VIX3M 1.04, SPY vs 200d +1.1%,
  BOCPD short-run prob 0.98, shift (Mahalanobis^2) 10.1
* Regime probabilities (display): bull 0.09 / transition 0.57 / shock 0.35
* ACI alpha 0.200 (target 0.2), risk multiplier 1.00
* Model trained through: 2026-10-01

## Holdings at last close

| Ticker | Shares | Price | Weight |
|---|---|---|---|
| (cash only) | | | |

## Orders queued for next open

IEF 14.0%, TLT 10.5%, SHY 7.0%, UNP 5.4%, CL 5.0%, REGN 5.0%, NEE 5.0%, PFE 5.0%, LMT 5.0%, TMO 5.0%, HON 5.0%, BLK 5.0%, GOOGL 3.9%, LQD 3.5%, JNJ 0.5%, COP 0.1%

## Top-10 model scores at last decision (2026-11-06)

| Ticker | E[excess 20d] | CVaR 20% | Convexity G | Boosted alpha | P(decile 9-10) |
|---|---|---|---|---|---|
| QBTS | +5.72% | 38.88% | 1.10 | +6.28% | 0.31 |
| RGTI | +4.28% | 38.28% | 1.02 | +4.82% | 0.28 |
| DDOG | +3.85% | 28.13% | 1.58 | +4.52% | 0.23 |
| ZS | +3.51% | 28.50% | 1.73 | +4.05% | 0.34 |
| REGN | +2.66% | 15.45% | 3.26 | +3.57% | 0.22 |
| SNOW | +3.10% | 24.84% | 1.46 | +3.51% | 0.32 |
| PANW | +2.36% | 27.37% | 1.28 | +2.74% | 0.31 |
| ON | +2.19% | 23.76% | 0.96 | +2.50% | 0.28 |
| MU | +1.87% | 28.27% | 1.30 | +2.44% | 0.23 |
| FTNT | +1.73% | 29.97% | 1.19 | +2.24% | 0.21 |
