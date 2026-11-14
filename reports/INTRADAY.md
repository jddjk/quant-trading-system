# Intraday (tick-level) trading of leveraged ETFs: what the data says, and what the system does

Question: leveraged ETFs move fast around events, in and out of regular hours. Should an online model
re-estimate expected profit and loss in real time and trade intraday (whole shares, extended hours) to
improve risk-reward, as a hedge-fund trader would?

Reproduce: `python -m qts.intraday.research` (results in `reports/intraday/`).

## 1. Test: intraday overlays on the daily `macro_trend_tqqq` signal

Hourly bars incl. pre- and after-market, Dec 2023 - Nov 2026 (includes the Aug 2024 yen-carry unwind and the
Apr 2025 tariff crash). Costs: 0.25% commission + 0.03% (regular) / 0.15% (extended) half-spread; fills at the
close of the bar after the signal. Overlay parameters were fixed before testing.

| | Return/yr | Sharpe | Worst fall | Trades/yr | Return/yr with ZERO costs |
|---|---|---|---|---|---|
| **Daily signal only** | **+21.2%** | **0.66** | -35% | 21 | +22.9% |
| + live volatility sizing (cut when realised vol jumps) | +1.9% | 0.24 | -36% | 86 | +7.0% |
| + intraday trend flip (act when QQQ crosses the 200-day level by 1%) | +17.0% | 0.58 | -38% | 28 | +20.4% |
| + volatility-scaled trailing stop (3 x daily vol) | +6.6% | 0.36 | -46% | 34 | +12.7% |
| + crash-bar cut (halve on a 3-sigma bar) | +0.5% | 0.23 | -37% | 98 | +12.5% |
| all four | -12.5% | -0.24 | -50% | 147 | |

5-minute bars (last 60 days only) gave the same ranking, except the trailing stop, which helped in that one
falling stretch; 60 days is too short to rely on.

**Catastrophe breaker** (sell when a holding falls X% below the previous close), real TQQQ 2010-2026, sold
1% below the trigger:

| Breaker | Return/yr | Worst fall | Times triggered |
|---|---|---|---|
| none | 28.8% | -47% | 0 |
| 10% | 26.4% | -47% | 54 |
| 15% | 28.5% | -47% | 7 |
| 20% | 28.6% | -47% | 1 |

## 2. Why intraday trading loses here

* **It is not only the fees.** Every overlay also lost with zero costs. Sharp intraday moves in leveraged
  ETFs tend to reverse within hours to days. Selling on a spike in volatility or a sharp drop sells near the low.
  This is the short-horizon reversal effect documented in the academic literature. Volatility-based sizing helps
  at monthly horizons, where volatility is persistent, not hour to hour.
* **Fees then make it much worse**: a round trip costs ~0.5% + spread, more than a typical hourly move's edge.
* **What funds do at tick level is different**: market making, statistical arbitrage and execution algorithms,
  with exchange co-location, rebates instead of commissions, and microsecond data. None of that is available
  through a retail API polled once a second at 0.25% per trade.

## 3. What the system does instead (how a fund's risk desk treats a leveraged-beta position)

* **Direction stays with the daily model** (`macro_trend_tqqq` or any armed strategy).
* **Real-time measurement, every ~2 seconds, every Toss session (incl. the overnight day market)**, from Toss
  tick prints (`/api/v1/trades`) and prices: `qts broker intraday`, shown in the dashboard (*Live risk*):
  * live volatility from tick-to-tick returns (30-minute exponential memory), next to the 20-day volatility;
  * per position: P&L today and vs. your average price, expected 1-day return for the model's current state,
    1-day 95% value-at-risk and expected shortfall, reward-to-risk;
  * **the probability that today's close flips the daily trend signal** (QQQ vs. its 200-day level, from the
    live price, live volatility and time left): this is the "prediction has changed" alarm, a session before
    the system acts.
* **One automatic action, off by default: the catastrophe breaker.** It fired once in 16 years at 20% and cost
  almost nothing; it is insurance against a crash beyond anything in the data (extended hours have no exchange
  circuit breakers). Whole-share limit orders, any allowed session; no re-buying until the next day.
* Fast reaction to **news** remains with the news watch / real-time stream (fee-gated).

## 4. On holding because of a good average price

Your average price is a sunk cost: it does not change what the position is likely to do next. Professional
traders decide from the forward-looking expected return and risk only. The average price matters for tax
(Korean overseas capital gains above 2.5 million won a year are taxed at 22%), which favours fewer, larger
decisions over frequent trading.
