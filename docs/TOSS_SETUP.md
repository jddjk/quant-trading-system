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

## News (optional keys)

`v6_*` strategies read recent company news for the top candidates and current holdings at each daily decision,
score each headline as good or bad news, and nudge the expected return. A name with clearly bad news
(score -0.5 or lower, 2+ articles) is not newly bought that week.
* Works without any key (Yahoo Finance headlines).
* More coverage: get a free key at finnhub.io and run `setx FINNHUB_API_KEY "your-key"`.
* Better scoring (optional, large download): `.venv\Scripts\pip install transformers torch`, then
  `setx QTS_NEWS_MODEL finbert`.
* Check it: `.venv\Scripts\python -m qts news NVDA AAPL` lists the headlines and their scores.
* Turn it off: `setx QTS_NEWS 0`.
* The news effect is small on purpose, and it is **not backtested**: no free archive of past news exists. Judge it
  by the paper account `v6_adaptive_100` over the coming months.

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
