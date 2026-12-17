@echo off
REM QTS remote agent runner. Double-click, or run with options:
REM   start_runner.bat            check env, make sure the Claude desktop app (remote bridge) runs, start the backtest loop
REM   start_runner.bat -Pull      also fast-forward the repo from GitHub first (skipped if you have local changes)
REM   start_runner.bat -NoLoop    without the local backtest loop
REM   start_runner.bat -CliServer fallback: 'claude remote-control' server in this window instead of the desktop app
REM Remote access goes through the desktop app: keep it open. Stop the loop: _agent\stop_runner.bat
cd /d "%~dp0\.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_runner.ps1" %*
pause
