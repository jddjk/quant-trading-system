# Working in this repository (also read by remote sessions started through `_agent/`)

Quant research and paper-trading system. Overview: README.md. Version history and current results:
docs/VERSION_HISTORY.md. Remote runner: _agent/README.md.

## Environment
- Windows PC, Python in `.venv` (`.venv\Scripts\python.exe`). Setup: `scripts\setup_windows.bat`.
- Tests: `.venv\Scripts\python.exe -m pytest -q tests` (golden tests tolerate ~1.5% NAV cross-CPU drift).
- CLI: `python -m qts <cmd>`; `python -m qts strategies` lists registered strategies.

## Rules
- **Never commit generated local outputs.** Local `qts paper run`, `autopilot`, `preview`, `intel`, `letf`, `gui`
  write to `~/QTS`. `paper/` in the repo is updated only by the daily GitHub Actions job (`qts-paper-bot`):
  do not edit `paper/*/state.json`, ledgers or `paper/LEADERBOARD.md` by hand.
- **Never commit merge-conflict markers.** `tests/test_repo_integrity.py` fails on them; run it before committing
  after any merge or pull with conflicts. (The 2026-11-16 merge committed markers and broke the daily run for a month.)
- Before pushing: `git fetch` and rebase/merge onto `origin/main` (the paper bot commits there every trading day).
- `qts backtest` / `qts compare` write into `reports/`. For exploratory runs use the local validation loop
  (`_agent\backtest_loop.ps1 -Once -Force -Strategies ...`, which runs in a separate worktree) and only commit
  report changes that are meant to be published.
- Long backtests (all strategies, > ~1 h): offload to GitHub Actions with `_agent\cloud_backtest.ps1`.
- Long research runs (qts/gmacro grids, options, macro regimes): `_agent\research.bat` on this PC (own worktree of
  origin/main, outputs in `%USERPROFILE%\QTS\research`); copy only results meant to be published into `reports/`.
- Live trading (`qts broker ... --execute`, arming a broker, Toss keys) is the user's action only. Never run it.
- Research results belong in `reports/<topic>/` (a Markdown report plus its CSVs; a `ticker` column gets chart links):
  the dashboard's Research results tab lists them automatically. Results the dashboard should show as live data
  (rankings, signals) go under `~/QTS` and get a reader in `qts/gui/` (no Streamlit there, so it can be tested).
- New strategies: add them through the registry without changing existing ones (docs/STRATEGIES.md); register
  fee-aware variants (0.25% Toss commission) rather than editing published ones.

## Validation status
- Latest local verdict: `%USERPROFILE%\QTS\agent\LATEST.md`; history: `%USERPROFILE%\QTS\agent\history.csv`.
- Treat Sharpe differences below ~0.1 as noise (vendor data revisions).
