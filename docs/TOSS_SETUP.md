# Running v5_deep_100 on your Toss Securities (토스증권) account

This connects the `v5_deep_100` strategy to your real Toss Securities account. It is written against Toss's
official Open API spec (v1.2.28) and tested against a simulated Toss server. It has **not** traded on a real
Toss account before yours.

**Every order is real.** Toss has no paper/test environment.

## How it manages the account (full mode)

* **Scope:** the whole **US-stock side** of the account. Korean (KRW) holdings are never touched.
* **Existing US holdings:** adopted. Anything the strategy doesn't want is **sold**, except tickers you exclude.
* **Sizing:** every run uses the **live** account value (USD cash + US holdings), so deposits and withdrawals
  are handled automatically.
  * Between weekly decisions, extra cash is invested into the current targets.
  * A cash shortfall is covered by trimming positions.
  * Orders that didn't fill are retried the next day.
* **Cash and margin:** 2% is kept as cash (adjustable). **Margin is never used.** Buys are capped at cash buying
  power; `v5_deep_100` is designed for 100% exposure, and overseas margin (미수) is force-sold if not repaid.
* **What it buys:** only what the instrument policy allows (individual common stocks / ADRs). Never inverse,
  single-stock leveraged, ETN, warrants or warned stocks. The strategy's T-bill portion (SHY) is kept as cash.
* **Execution:**
  * Whole shares go as limit orders just above the ask (buys) or below the bid (sells).
  * If an order doesn't fill within 2 minutes, it's re-priced up to three times.
  * Prices never go more than 1.5% beyond the live price at the time of trading.
  * Leftovers are cancelled and retried the next day; a fractional remainder is bought by dollar amount.
  * Every fill's slippage is recorded.
* **Timing (default: regular session only):**
  * Once a day at 10:30 New York time (00:30 Korea time; 23:30 during US summer time).
  * Orders only go out between 15 minutes after the open and 65 minutes before the close.
  * The first run starts from the latest daily preview (or, failing that, the latest weekly decision), so you
    don't wait for the weekly rebalance.
* **Extended hours (optional, `--sessions extended`):** also trades in Toss's day market, pre-market and
  after-market. See "Extended hours and the gap guard" below.

## Step 1. Issue a Toss Securities API key

1. On a **PC browser**, log in to the Toss Securities web trading site (WTS).
2. Go to **Settings → Open API** and apply / agree to the terms if asked.
3. Issue a **client ID** and **client secret**. Copy them somewhere private, such as a password manager.
   Never paste them into chats, e-mails or files in the repository.
4. In the same menu, find **allowed IPs (허용 IP)** and register your computer's **public IP address**.
   Find it by opening https://ifconfig.me in the browser on that computer.
   * If your home internet's IP changes later, calls fail with `403`; the program says so, and you update the
     IP in the same menu.
   * Menu names may differ slightly from these instructions; check Toss's help pages if you can't find them.
5. If you previously shared a key anywhere, **delete that old key** in the same menu.

## Step 2. Save the key on your computer (Windows)

Open **Command Prompt** and run these two lines with your own values:
```bash
setx TOSS_CLIENT_ID "paste-your-client-id"
```
```bash
setx TOSS_CLIENT_SECRET "paste-your-client-secret"
```
Close that window. Programs started after this will see the key.
(Mac: add `export TOSS_CLIENT_ID="..."` and `export TOSS_CLIENT_SECRET="..."` to `~/.zshrc`, then open a new Terminal.)

## Step 3. Update the program

In GitHub Desktop click **Fetch origin → Pull origin**, then run `scripts\setup_windows.bat` once more. It's quick
when nothing changed, and installs anything new.

## Step 4. Check the connection (read-only)

Open Command Prompt in the project folder (`C:\dev\quant-trading-system`) and run:
```bash
.venv\Scripts\python -m qts broker status
```
You should see your US holdings and USD cash buying power. If you get `403`, recheck the allowed IP (Step 1.4).
If you get `invalid_client`, recheck the key (Step 2).

**Make sure there's USD cash.** The system only spends USD. Convert KRW to USD in the Toss app if needed.
(Sales of your existing US holdings also become USD cash.)

## Step 5. Arm full mode (one-time confirmation)

```bash
.venv\Scripts\python -m qts broker arm --mode full --until 2027-05-07
```
* It lists your current US holdings that may be sold, then asks you to type `v5_deep_100 FULL`.
* To keep certain US holdings untouched, add for example `--exclude AAPL,TSLA`.
* Optional: `--reserve-pct 5` keeps 5% in cash; `--max-slippage 1.0` is stricter on prices.
* Optional: `--sessions extended` and `--guard-drop 8 --guard-keep 50` (see below).
* To change any setting later, run `arm` again with the new options (it replaces the old ones).

**Before the first real trade, look at what it would do (sends nothing):**
```bash
.venv\Scripts\python -m qts preview
```
```bash
.venv\Scripts\python -m qts broker plan
```
`broker plan` prints every sell and buy. If you don't like it, `disarm`, or re-arm with `--exclude`.

## Step 6. Start the autopilot with the broker step

Close any running autopilot window, then double-click `scripts\autopilot_windows.bat`:
* end date: `2027-05-07`
* broker question: type `toss`

Leave it running. Each weekday it:
* updates the model after the close (~06:45 Korea time);
* refreshes the candidate preview;
* trades the account at 10:30 New York time (00:30 Korea time).

The first trades happen at the first 10:30 New York run after you arm.

To trade right away during US market hours (from 15 minutes after the open, i.e. 23:45 / 22:45 Korea time):
```bash
.venv\Scripts\python -m qts broker sync --execute
```

## Step 7. Watch

Double-click `scripts\dashboard_windows.bat`:
* **My real account:** click *Load / refresh from broker*. Shows your actual Toss US holdings, cash, P&L,
  each holding's current vs target weight and what the next run would do (keep / trim / buy more / SELL /
  excluded), and whether a trading window is open now. Needs the API key in the environment (Step 2).
* **Simulation overview:** the separate $100,000 paper account the model also runs. It is not your money.
* **Orders & trades:** each day's plan and whether it was sent.
* **Candidates:** the daily preview of what the model wants and why.
* **Compare accounts:** all paper accounts on one chart from a common start date (or each from its own start),
  with SPY / QQQ, after commission, plus return, vs SPY, volatility, Sharpe and max drawdown. Choose this PC's
  accounts or the GitHub bot's accounts in the repository (`git pull` to refresh them).
* **Forward research:** daily out-of-sample records of research hypotheses (VRP > 2 put writing, the
  leading-indicator macro stacker; reports/gmacro/GMACRO.md). Signals only, no orders.

## Extended hours and the gap guard (optional)

**Extended hours** (`--sessions extended`): besides the regular session, orders may also go out in Toss's
day market (주간거래), pre-market and after-market.
* There, only **whole-share limit orders** are sent; fractional/dollar-amount orders are regular-session only
  (Toss rule), so fractions wait for the regular session.
* Orders are skipped when the bid-ask spread is wider than 2%, and the 1.5% price cap still applies.
* The autopilot then also runs the broker step right after the daily update (after-market, ~17:00 New York),
  so new weekly decisions are acted on that evening instead of the next morning.
* Trade-off: liquidity is thin outside regular hours, so expect wider spreads and more unfilled orders.

**Gap guard** (`--guard-drop 8 --guard-keep 50`): every 30 minutes the autopilot compares your managed holdings
at live prices with the last regular close.
* If they are down 8% or more, it sells down to 50% of each position, in the first allowed window (any window
  with `--sessions extended`; otherwise at the next regular open).
* It fires at most once a day. Afterwards nothing is re-bought until the next weekly decision.
* Check it by hand anytime: `.venv\Scripts\python -m qts broker guard`.
* Trade-off: in our backtest diagnostics, selling after a sharp drop usually **hurt** returns, because rebounds
  were frequent. Use the guard as disaster insurance with a wide threshold (8–10%), not as a trading signal.

## How aggressive is it? (choosing a strategy)

The strategy is the aggressiveness setting. Backtests: `reports/V6_ADAPTIVE.md` and `reports/V5_AND_DEEP.md`.

| Strategy | Style | Notes |
|---|---|---|
| `v5_meta_kelly_shift` | conservative | lower volatility, cuts exposure when the regime shifts |
| `v5_deep_100` | balanced | always ~100% in stocks |
| `v6_adaptive_100` | adaptive | bull 100% concentrated, sideways 90%, bear 45%; sector-flow and news tilts; no leverage |
| `v6_adaptive_lev150` | adaptive + aggressive | as above, plus 25% TQQQ in confirmed bull markets (~150%) |
| `v5_deep_ens_130` / `v5_deep_ens_220` | aggressive | 2x/3x theme ETFs all the time |
| `macro_trend_tqqq` | leveraged ETFs only | TQQQ by trend + volatility sizing, macro overlays, TMF / UGL defence; no individual stocks (reports/MACRO_LETF.md) |

Strategies marked with leverage buy 2x/3x index ETFs: Korean rules require the leveraged-ETF course and deposit on
your Toss account first, and they use the policy `kr_retail_leveraged_index` (the dashboard sets it for you).

## Controls in the dashboard (no commands needed)

Open the dashboard, tab **My real account**, section **Controls**:
* **Hold list:** pick holdings the system must never buy or sell (same as `--exclude`), then *Save hold list*.
  Removing a ticker asks for confirmation, because the system may then sell it.
* **Disarm:** stops all orders; positions stay as they are.
* **Arm / switch strategy:** choose the strategy, scope (whole US account or a budget), end date, trading hours,
  cash reserve, gap guard and hold list; type the confirmation phrase shown (e.g. `v6_adaptive_100 FULL`) and
  click *Arm*. Arming a new strategy disarms the old one.
  The running autopilot follows the armed strategy from its next step; no restart needed. The first run after a
  switch rebalances to the new strategy's targets.

Command-line equivalents: `qts broker hold --exclude KO,IREN`, `qts broker disarm`, `qts broker arm ...`.

## When does it trade? (no manual commands)

| When (New York time) | What | Orders? |
|---|---|---|
| Every weekday 16:45 (after the close) | Model update; on rebalance days (every 5th trading day, or earlier on a trigger) a new weekly decision; daily preview | No |
| Same evening, after-market (only with `--sessions extended`) | Executes a new weekly decision right away | Yes |
| Next weekday 10:30 | Executes a new weekly decision, otherwise daily maintenance | Yes |
| Every 30 min (only with a gap guard) | Sells down if holdings fall past the threshold | Only on a large drop |
| Every 15 min (only with news watch on) | Reacts to fresh material news (see below) | Only if the news outweighs the fees |

Off-schedule decisions (the 5-day clock then restarts) happen when:
* the market regime engine escalates (calm -> transition -> shock);
* the strategy loses more than 6% in one day;
* the strategy's own trigger fires: crash filter on/off, the 200-day trend insurance (`v5_deep_100`: exposure
  more than 15% away from its target), or a market-state change (`v6`/`v7`).
Daily maintenance only: sells names no longer wanted; invests a deposit (cash above 3% of the account); trims
on a cash shortfall; retries unfilled orders; tops up a position more than 2% of the account below target.
It runs at most once a day and skips orders under 0.25% of the account.
The system never trades towards a target price.

## Fees

* **Real account:** the dashboard shows Toss's own P&L **after fees and taxes** for each holding, and the fees
  paid on the system's orders (Toss reports commission and tax for every fill).
* **Commission rate:** `qts broker status` reads your account's actual US rate from Toss and saves it. Toss's
  standard rate is 0.25% per trade, lower during promotions.
* **Simulations:** paper accounts and backtests charge spreads and market impact, but **no commission**.
  The dashboard and the leaderboard therefore also show the result **after commission**, deducted from every
  simulated trade.
* **Why it matters:** the strategies trade the equivalent of the whole account about 25 times a year. At 0.25%
  per trade that costs roughly 6 percentage points of return a year. `v7_*` strategies include the commission
  in their decisions, so they trade less (see `reports/V6_ADAPTIVE.md`).

## News

* **Which strategies:** `v6_*` and `v7_*` use news in their rankings. `v5_*` don't. The news watch below works
  with any armed strategy, including `v5_deep_100`.
* **Sources:** Yahoo Finance headlines (no key needed). For wider and faster coverage, add a free Finnhub key:
  `setx FINNHUB_API_KEY "your-key"`.
* **In the ranking:** the news of the last 7 days is read once a day, at the daily update after the close. It
  shifts each stock's expected return. A name with clearly bad news is not newly bought that week.
* **News watch (optional, intraday):** every 15 minutes, for your holdings and the top 15 candidates, it reads
  only articles it has not seen before and combines them with the model's forecast. It trades only when the news
  changes the expected return by more than the round-trip fees plus 0.5%:
  * bad news on a holding, and the expected return turns negative: sells half of it;
  * good news on a top-15 candidate you don't hold: buys up to 3% of the account, from spare cash only;
  * a holding jumps more than 3 daily standard deviations with no good news: trims it back to target (takes the
    unexplained jump as profit, since such jumps often fade);
  * good news on a holding: keeps it.
  These changes stay until the next weekly decision, so daily maintenance doesn't undo them. Orders go out only
  in allowed sessions (with `--sessions extended` also day / pre / after market); news that arrives while
  trading is closed is acted on at the next window.
* **Speed:** without the real-time stream, the watch checks every 15 minutes (reaction ~15-30 min). With the
  stream (below), a few seconds. Professional news traders react in microseconds from inside the exchange, so
  the very first price move is usually gone either way.

### Real-time news stream (seconds)

Alpaca (a US broker) offers a free market-data account whose news feed (Benzinga) is **pushed** to your PC within
seconds of publication. QTS only reads news from it; nothing is traded at Alpaca.

1. Sign up at alpaca.markets (free). In the dashboard, use the **Paper** account; it has the same data keys.
2. Generate an API key (**API Keys → Generate**). Copy the key ID and secret somewhere private.
3. Command Prompt:
   ```bash
   setx APCA_API_KEY_ID "your-key-id"
   ```
   ```bash
   setx APCA_API_SECRET_KEY "your-secret"
   ```
4. Update: GitHub Desktop **Pull origin**, then run `scripts\setup_windows.bat` (installs the stream library).
5. Close and reopen the autopilot and the dashboard windows (so they see the new keys).
6. Dashboard → My real account → *News & fee settings*: turn on **News watch** and **Real-time news stream**,
   pick the news weight, *Save settings*.
7. Optional, to also act in the day / pre / after market: re-arm with *Trading hours: also day / pre / after
   market* (whole-share limit orders there).

The autopilot then keeps the stream connected (and reconnects it). The same panel shows the stream's state, the
measured delay of each headline, and the recent headlines about your holdings and candidates. Test it by hand:
`.venv\Scripts\python -m qts broker news-stream` (Ctrl+C to stop).

End-to-end delay: news publication -> your PC ~1-3 s; scoring < 0.1 s; order to Toss ~0.2-2 s. Orders still
wait for a trading window (regular session always; day / pre / after market only if armed for them), and the
fee gate still applies.
* **News weight:** dashboard → My real account → *News & fee settings* (or
  `qts broker settings --news-weight 2 --news-watch on`). 0 ignores news; 1 is the default; 2 doubles the
  ranking effect, the amount sold on bad news (up to 100%) and bought on good news (up to 6%).
* **Not backtested:** there is no free archive of past news. Judge it on the live record.
* Check the feed any time: `.venv\Scripts\python -m qts news NVDA AAPL`.

## Live risk monitor (tick level)

Dashboard -> My real account -> *Live risk*: turn on the monitor (the autopilot runs it; or by hand:
`.venv\Scripts\python -m qts broker intraday`). Every ~2 seconds, in every Toss session including the
overnight day market, it shows live volatility, P&L, 1-day value-at-risk, expected return for the model's
state, and the probability that today's close flips the trend signal.
It does not trade on short-term moves: tests showed that lowers returns (reports/INTRADAY.md). Optional
catastrophe breaker: sell a holding that falls more than the set % below yesterday's close (e.g. 20%); no
re-buying until the next day.

## Should I run `broker sync --execute` myself?

Usually no; the autopilot does it every weekday. Running it again is safe, but rarely useful:
* A weekly decision is executed **once**. Repeating the command doesn't trade it again.
* Between decisions, maintenance runs **at most once a day**. A second run the same day prints "nothing to do"
  and sends nothing.
* Maintenance never sends orders below 0.25% of the account, and only tops up a position that is more than 2% of
  the account below target. Small price drifts don't cause trades.
* Two runs can't trade at the same time (autopilot and your command): the second one stops before sending.

When to run it yourself:
* **To look** (any time, sends nothing): `.venv\Scripts\python -m qts broker plan`, or the dashboard.
* **After a deposit or withdrawal**, to act today instead of tomorrow:
  `.venv\Scripts\python -m qts broker sync --execute --force`.
* **The autopilot missed a day** (PC off): `.venv\Scripts\python -m qts broker sync --execute`.

## Emergency controls

| Want to... | Do |
|---|---|
| Stop all orders immediately | Dashboard: *Turn kill switch ON* (or create the file `C:\Users\<you>\QTS\KILL_SWITCH`) |
| Stop trading, keep positions | `.venv\Scripts\python -m qts broker disarm` |
| Sell all managed US holdings | `.venv\Scripts\python -m qts broker liquidate` (type `SELL ALL`; during market hours) |

## Costs, taxes and risks the backtest did not include

* **Commission and FX spread.** The strategy turns over ~26x a year, so each 0.1% commission costs about
  2.6%/yr. Check Toss's US commission rate.
* **Tax.** Selling your current holdings realises gains. Overseas capital gains above ₩2.5M/year are taxed at 22%.
* **Model risk.** The backtest used a hindsight-chosen universe; the deep model is one random seed; there is no
  live record yet. Expect drawdowns of -25% or worse at some point.
* **Operational risk.** If your computer sleeps or loses internet, that day is skipped (it catches up the next
  run). The kill switch works only while you can reach the computer.
