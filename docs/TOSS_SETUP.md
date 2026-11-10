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
* **Timing:**
  * Once a day at 10:30 New York time (00:30 Korea time; 23:30 during US summer time).
  * Orders only go out between 15 minutes after the open and 65 minutes before the close.
  * The first run starts from the latest daily preview, so you don't wait for the weekly rebalance.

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
* **Overview:** the live account section shows the mode, recent fills, and average slippage.
* **Orders & trades:** each day's plan and whether it was sent.
* **Candidates:** the daily preview of what the model wants and why.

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
