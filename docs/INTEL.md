# Hourly market intelligence and live re-evaluation

## 1. Market-intel report (every hour)

What it contains (dashboard tab **Market intel**, files in `<data folder>/intel/<date>/<HHMM>.md`):
* **Market snapshot**: Nasdaq-100, S&P 500, VIX, 10-year yield, trend vs the 200-day average.
* **Your holdings and candidates first**: their new SEC filings and news.
* **Red flags**: filings from companies that look failing or suspicious.
* **All new filings of listed companies** since the last report (8-K, 10-Q, 10-K, S-1, prospectuses, 13D,
  late-filing notices, foreign 6-K), **grouped by sector**, each with:
  * class: mega / large / mid / small / micro-cap (shares outstanding x price), growth (revenue +20%/yr),
    shrinking, profitable;
  * risk score 0-100 with the reasons (price below $1, negative equity, under a year of cash, heavy dilution,
    late filings, frequent share offerings, tiny revenue vs. market value...): healthy / watch / speculative /
    likely failing;
  * what the filing means in plain language and its tone (e.g. 8-K item 4.02 "past statements can't be relied
    on", 3.01 delisting notice, 2.02 results, 5.02 executive change);
  * optional AI summary of the most important filings: key numbers, sentiment, importance, red flags.
The rule-based parts need no key and cost nothing. Source: SEC EDGAR (official, free).

### Setup (Windows)
1. SEC asks automated tools to identify themselves. Use your own name and e-mail:
   ```bash
   setx SEC_USER_AGENT "Your Name your@email.com"
   ```
2. Optional, for AI summaries: an Anthropic API key from console.anthropic.com:
   ```bash
   setx ANTHROPIC_API_KEY "your-key"
   ```
   Cost: about $0.05 per filing analysed (model `claude-opus-5-5`, $4 / $20 per million input / output tokens;
   a filing is ~10-15 thousand tokens). At most `intel_ai_max` filings per report (default 15), holdings and red
   flags first, each filing only once: worst case about $0.75 an hour. To spend less, lower `intel_ai_max`
   or set `intel_ai_model` to `claude-haiku-5-5` (about 40x cheaper, less thorough) in `<data folder>/settings.json`.
3. Pull the update and run `scripts\setup_windows.bat`; reopen the autopilot and dashboard windows.
4. Dashboard -> Market intel: turn on **Hourly report with the autopilot** (and AI summaries), Save.
   **Run now** builds one immediately (the first run reads the whole recent feed and can take several minutes;
   later runs only read new filings). By hand: `.venv\Scripts\python -m qts intel`.

## 2. Candidates with prices and targets, re-evaluated hourly

Dashboard tab **Candidates & targets** (and `qts preview`):
* per candidate: last price, live price, **entry (limit) price** (the limit the system would place, 0.2% above
  the last price), **20-day target** = price x (1 + the model's expected 20-trading-day return), good case
  (roughly the best 10% of outcomes) and bad case (worst 20%), and the remaining move to the target from the
  live price;
* what the strategy would hold now, with **exit levels** for trend-followed ETFs (e.g. "sell if it closes below
  its 200-day average at $X") and the re-entry level for `macro_trend_tqqq`;
* the leveraged-ETF themes of `v8_deep_ens_220_fee`: price, 200-day average, momentum, held or not.

Frequency: with the autopilot running, the candidates and targets are **re-evaluated every hour during the US
session** with live prices (marked PROVISIONAL), and once more after the close (final). The **Re-evaluate now**
button does it on demand.

Important: targets are statistical expectations over about 20 trading days, not sell orders. The strategies
trade on their schedule (weekly rebalance plus triggers), because trading more often costs more in fees than it
earns (reports/INTRADAY.md, reports/STRATEGY_MENU.md).
