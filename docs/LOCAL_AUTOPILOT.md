# Running paper trading automatically on your own computer

The autopilot runs the simulated trading step every US trading day, on its own, until an end date you choose.
No real money is involved.

* Every weekday at **16:45 New York time** (after the close) it records today's fills at the opening price,
  values every account at the close, and decides tomorrow's orders.
  In Korea that is **06:45 KST** (November to mid-March) or **05:45 KST** (mid-March to early November).
* Each strategy trades its own simulated $100,000 account. Results go to `~/QTS`, separate from the cloud
  accounts in the GitHub repository (which keep running too).
* If the computer was asleep or off, the next run catches up the missed days automatically.
* On the end date it writes `~/QTS/paper/FINAL_REPORT_<date>.md` and stops.

## One-time setup (about 15 minutes)

1. **Install Python 3.13 (or 3.12)** from https://www.python.org/downloads/
   (Windows: tick "Add python.exe to PATH" in the installer). Newer versions such as 3.14/3.15 are not yet
   supported by all required packages; they can stay installed, the setup script picks 3.13/3.12.
   Keep the project folder **outside OneDrive** (e.g. `C:\dev\quant-trading-system`).
2. **Install Git** from https://git-scm.com/downloads, or GitHub Desktop.
3. **Download the code.** The repository is private, so Git will ask you to sign in to GitHub in the browser
   the first time:
   ```bash
   git clone https://github.com/jddjk/quant-trading-system
   ```
4. **Install the dependencies.** Run this inside the `quant-trading-system` folder (Windows: in "Command Prompt";
   Mac: in "Terminal"):
   ```bash
   python -m pip install -r requirements.txt
   ```
   (On a Mac, use `python3` instead of `python` everywhere.)
5. **Stop the computer from sleeping.** Windows: Settings > System > Power > Sleep: *Never* (when plugged in).
   Mac: System Settings > Battery/Energy > prevent automatic sleeping. The autopilot also asks the OS to stay
   awake while it runs, but the power setting is the reliable fix. Keep it plugged in.

## Start it

Start **before Monday's US open (Monday 23:30 KST)**. The first run makes its decisions from Friday's close,
and those orders are filled at Monday's opening price.

* **Windows:** double-click `scripts\autopilot_windows.bat` and type the end date, e.g. `2027-05-07`.
* **Mac / Linux:**
  ```bash
  ./scripts/autopilot_mac_linux.sh 2027-05-07
  ```
* Or directly:
  ```bash
  python -m qts autopilot --until 2027-05-07
  ```

Leave the window open. The first run downloads about 15 years of data and trains the models, which takes about
5-10 minutes. Daily runs then take 1-3 minutes, and a few more minutes once a month when models are retrained.

Options:
* `--strategy v5_deep_100 --strategy v3_alpha_trend`: run only some strategies (default: all 14).
* `--at 17:30`: a different daily run time (New York time).
* `--home D:\QTS`: a different data folder.

## Watch it

| What | Where |
|---|---|
| Ranking of all accounts | `~/QTS/paper/LEADERBOARD.md` (Windows: `C:\Users\<you>\QTS\paper\LEADERBOARD.md`) |
| One account: holdings, chart, queued orders | `~/QTS/paper/<strategy>/REPORT.md` and `equity.png` |
| Every simulated trade | `~/QTS/paper/<strategy>/trades.csv` |
| What the autopilot did and when | `~/QTS/logs/autopilot.log` |
| **Live estimated values during the US session** | `python -m qts paper live --watch 300` (refreshes every 5 min, read-only) |

## Stop, restart, after a reboot

* **Stop:** close the window or press Ctrl+C. Accounts are saved after every run.
* **Restart:** start the launcher again with the same end date. It catches up any missed days.
* **Start automatically after a reboot (optional):**
  * Windows: Task Scheduler > Create Basic Task > trigger *When I log on* > action *Start a program* >
    program `C:\path\to\quant-trading-system\scripts\autopilot_windows.bat`, argument `2027-05-07`.
  * Mac: System Settings > General > Login Items > add a small `.command` file containing
    `cd /path/to/quant-trading-system && ./scripts/autopilot_mac_linux.sh 2027-05-07`.

## Good to know

* Nothing is ever sent to a broker. Real orders require the separate `qts broker` commands (see `docs/BROKERS.md`).
* The deep-learning strategies need `jax`, which `requirements.txt` installs. The desktop executable does not
  include it, so for all 14 strategies run from source as above.
* US market holidays are handled automatically (the run finds no new trading day and does nothing).
* The cloud copy (GitHub Actions) runs the same strategies every weekday after the close, independently of your
  computer. Comparing the two is a good sanity check: they should agree closely.
* Neither the autopilot nor GitHub Actions uses Claude: they are ordinary Python programs. Claude is only involved
  when you chat with it.
