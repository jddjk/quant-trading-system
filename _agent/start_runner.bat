@echo off
REM QTS remote agent runner. Double-click, or run with options:
REM   start_runner.bat            check env, start desktop app, backtest loop, Remote Control server
REM   start_runner.bat -Pull      also fast-forward the repo from GitHub first (skipped if you have local changes)
REM   start_runner.bat -NoLoop    without the local backtest loop
REM   start_runner.bat -NoRemote  without the 'claude remote-control' server (desktop app only)
REM Stop everything: close this window and run _agent\stop_runner.bat
cd /d "%~dp0\.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_runner.ps1" %*
pause
