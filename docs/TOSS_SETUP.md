# Connecting a strategy to your Toss Securities (토스증권) account

The adapter (`qts/brokers/toss.py`) is written against Toss Securities' official Open API spec
(v1.2.28) and tested against a simulated server that returns the same response shapes. It has **not**
yet placed an order on a real Toss account. Start with a small amount.

**Toss has no test or paper mode: every order sent through the API is real.** That is why live orders
need a one-time "arm" step, and why everything defaults to a dry run.

## 0. Security first

* Treat your client secret like a password. If it has ever been pasted into a chat, an e-mail or a file
  in a repository, **revoke it and issue a new one** in the Toss Securities app.
* The program reads keys only from environment variables on your computer. It never writes them to the
  repository. (It caches the short-lived access token in `~/QTS/.secrets/`, readable only by you.)

## 1. What the system will and won't do

* It trades a **sub-account**: the dollar budget you choose. It sizes every position from the
  sub-account's value and **never sells or buys anything it didn't buy itself**. Your existing holdings
  are untouched, so **there is no need to sell what you own.**
* It buys only what your **instrument policy** allows (`kr_retail_basic`, the default): individual common
  stocks and ADRs from the strategy's universe. It never buys:
  * inverse products, or leveraged products on individual stocks;
  * ETNs, warrants or preferred shares;
  * stocks under an exchange warning (investment warning/risk, liquidation, overheated);
  * anything not on its allowlist.

  It checks both its own allowlist and Toss's instrument data (`securityType`, `leverageFactor`,
  `isCommonShare`, warnings). Selling is never blocked.
* With `v5_deep_100` and `kr_retail_basic`, the strategy's T-bill portion (SHY, used when the 200-day
  trend filter is on) is **kept as cash**. To allow plain ETFs such as SHY, use
  `--policy kr_retail_basic_with_shy`. 2x/3x index ETFs are only possible with
  `--policy kr_retail_leveraged_index` (leave this off while you use no leverage).
* Orders:
  * Buys are **dollar-amount market orders**, so fractional shares are possible and small budgets work.
  * Sells are market orders by quantity, fractional allowed.
  * Both are sent only between 15 minutes after the US open and 65 minutes before the close (Toss accepts
    dollar-amount and fractional orders until 1 hour before the close).
  * Each order carries a unique client order ID, so a resend never duplicates it.
* It refuses to send anything if:
  * the strategy's decision isn't from the latest close;
  * Toss's price differs from the last close by more than 8% (for buys);
  * a single buy exceeds 15% of the sub-account, or turnover exceeds 60% (105% for the first deployment);
  * your USD buying power is too low;
  * the `KILL_SWITCH` file exists;
  * the armed period has ended.

## 2. One-time setup

1. Do the setup in `docs/LOCAL_AUTOPILOT.md` (Python, the code, `pip install -r requirements.txt`).
2. In the Toss Securities app, apply for the Open API and create a **new** client ID and secret.
3. Put them in environment variables (replace the placeholders with your new values):
   * Windows (Command Prompt, then open a new window):
     ```bash
     setx TOSS_CLIENT_ID "your-new-client-id"
     ```
     ```bash
     setx TOSS_CLIENT_SECRET "your-new-client-secret"
     ```
   * Mac (Terminal), add to `~/.zshrc`, then open a new Terminal:
     ```bash
     export TOSS_CLIENT_ID="your-new-client-id"
     export TOSS_CLIENT_SECRET="your-new-client-secret"
     ```
4. **Check the connection (read-only, sends no orders):**
   ```bash
   python -m qts broker status
   ```
   It shows your US holdings, your USD buying power, and which positions are yours versus system-managed.
5. **Convert some KRW to USD in the Toss app.** The system only uses USD buying power.

## 3. Run it: dry run first, then a small amount

1. Start the autopilot with the broker step. It paper-trades daily and, at 10:30 New York time, prepares
   the broker orders for the latest decision. **Nothing is sent until you arm it.**
   ```bash
   python -m qts autopilot --until 2027-05-07 --strategy v5_deep_100 --broker toss
   ```
2. Open the dashboard and watch for 1-2 weeks:
   ```bash
   python -m qts gui
   ```
   The *Orders & trades* tab shows each planned order, and *Candidates* shows why stocks were picked or not.
   You can also produce a plan any time:
   ```bash
   python -m qts broker plan --budget 1000
   ```
3. When you're comfortable, **arm** it with a small budget (you type a confirmation once):
   ```bash
   python -m qts broker arm --budget 1000 --until 2027-05-07
   ```
   From then on, on each decision day (weekly), the 10:30 New York step sends the orders automatically.

## 4. Controls

| Want to... | Do |
|---|---|
| Stop all live orders immediately | Dashboard sidebar: *Turn kill switch ON*, or create a file `~/QTS/KILL_SWITCH` |
| Stop trading but keep positions | `python -m qts broker disarm` (or the dashboard button) |
| Sell everything the system bought | `python -m qts broker liquidate` (type `SELL ALL`; only during the safe trading window) |
| See what happened | Dashboard, or `~/QTS/broker_log/<date>.jsonl` (every plan, order and response) |

## 5. Costs and taxes the backtest doesn't include (read this)

* **Commission and FX.** The backtest assumed about 0.02% per trade. Toss charges a commission on US
  trades, and converting KRW to USD has a spread. `v5_deep_100` turns its portfolio over about 26 times a
  year, so **each 0.1% of commission costs roughly 2.6% a year.** Check the current rates in the app
  (or the API's `GET /api/v1/commissions`) and lower your expectations accordingly.
* **Tax.** Korean residents pay capital-gains tax on overseas stock profits above the annual allowance
  (22% including local tax, above ₩2.5M per year at the time of writing). Dividends have 15% US
  withholding.
* **Model risk.** The backtest uses a hindsight-chosen universe, the deep model is one random seed, and
  the paper record is only days old. Size the budget so that a 30-50% loss of it would not hurt you.
