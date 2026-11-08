# Connecting a strategy to a real brokerage account

**Short answer: yes, it is designed for it, but go in three steps and do not skip any.**

| Step | What | Money at risk | Exit criterion |
|---|---|---|---|
| 1 | Simulated paper accounts (this repo, running now) | none | >= 6-12 months; beats SPY/60-40 risk-adjusted; live is close to the backtest |
| 2 | **Broker paper account** mirrored by `qts broker sync` | none | 1-3 months; broker fills match the simulation (slippage within a few bp) |
| 3 | Live account, **small size first** | real | scale up only after months of live results |

## How it works

The paper engine decides target weights at each close. `qts broker sync` reads those targets from
`paper/<strategy>/state.json`, compares them with the broker's positions, and sends whole-share
**market-on-open** orders, matching what the simulation assumes. The simulated paper account
keeps running unchanged, so you can compare simulated vs real fills.

```bash
python -m qts broker status --strategy v1_decile_lgbm
```

```bash
python -m qts broker plan --strategy v1_decile_lgbm
```

```bash
python -m qts broker sync --strategy v1_decile_lgbm --execute
```

### Safety rails (in code, `qts/brokers/sync.py`, unit-tested)

* **Dry run by default.** Nothing is sent without `--execute`.
* **Live money needs three things:** `--live`, environment variable `QTS_ALLOW_LIVE=1`, and typing
  the strategy name at a prompt.
* **Kill switch:** create a file named `KILL_SWITCH` in the data folder and nothing will be sent.
* **Limits:** a single buy is capped at 15% of equity (`QTS_MAX_ORDER_FRAC`), and total turnover per
  sync at 60% (`QTS_MAX_TURNOVER`), or 110% when the regime engine escalates.
* **Leveraged strategies** (`v3_alpha_trend_lev130`) need a margin account. The first sync deploys about
  130% of equity, which the 60% turnover cap blocks. For that one-time initial deployment, run with
  `QTS_MAX_TURNOVER=1.4`.
* **Stale-decision check:** refuses if the strategy's decision isn't from the latest close.
* **Audit log:** every plan and broker response is appended to `broker_log/<date>.jsonl`.

## Brokers

### Alpaca (implemented: `qts/brokers/alpaca.py`)
* Free paper-trading account with an API key; US stocks/ETFs; commission-free.
* Non-US residents: Alpaca offers international accounts in many countries. **Check that your
  country is supported** before planning on it for live trading. The *paper* account is the
  important first step either way.
* Set credentials as environment variables (never commit them):
  `APCA_API_KEY_ID`, `APCA_API_SECRET_KEY`.
* On GitHub: add them as **repository secrets** with the same names. The `broker-paper-sync`
  workflow then mirrors `v1_decile_lgbm` into the Alpaca **paper** account every weekday at
  13:00 UTC (before the US open, so market-on-open orders are accepted). It does nothing if the
  secrets are missing, and it can never trade live (it does not pass `--live`).

### Interactive Brokers (not yet implemented)
Available to residents of most countries, including Korea. Implement `Broker` in
`qts/brokers/ibkr.py` using the TWS/IB Gateway API (`ib_async`). It needs a running gateway, so
it is better run on your own PC than on GitHub Actions.

### Korea Investment & Securities (KIS) Open API (not yet implemented)
Supports US stocks and has a mock-trading (모의투자) environment. Implement `Broker` in
`qts/brokers/kis.py` against its REST API (OAuth token plus overseas-stock order endpoints).
Ticker/exchange mapping (NASD/NYSE/AMEX) is needed.

To add any broker: subclass `qts.brokers.base.Broker` (6 methods), register it in
`sync.make_broker`, and copy the `FakeBroker` tests in `tests/test_brokers.py`.

## Things that differ from the simulation

* Whole shares only (the simulation allows fractions). Expect about 0.5-1% residual cash.
* Market-on-open fills can differ from the official open print, especially for less liquid names.
* Dividends arrive on the pay date, not the ex-date. Taxes (e.g. 15% US withholding for many
  non-US residents) and FX are not simulated.
* Brokers may reject orders (halts, buying power, pattern-day-trader rules on margin accounts
  under $25k). Rejections are logged; the next sync retries naturally.

*This software is for research. Nothing here is investment advice; you are responsible for any
real-money trading.*
