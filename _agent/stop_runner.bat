@echo off
REM Stops the background backtest loop started by start_runner.bat (only that process).
REM The Remote Control server stops when you close its window (or press Ctrl+C there).
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0stop_runner.ps1"
pause
