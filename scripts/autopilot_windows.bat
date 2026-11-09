@echo off
REM QTS autopilot launcher (Windows). Double-click, or: scripts\autopilot_windows.bat 2027-05-07 [toss]
REM Data and accounts go to %USERPROFILE%\QTS. Close this window (or Ctrl+C) to stop.
cd /d "%~dp0\.."
set PY=python
if exist .venv\Scripts\python.exe set PY=.venv\Scripts\python.exe
set UNTIL=%1
if "%UNTIL%"=="" set /p UNTIL=Run until which date (YYYY-MM-DD)?:
set BROKER=%2
if "%BROKER%"=="" set /p BROKER=Also prepare orders for a broker? Type toss, or press Enter for paper only:
if "%BROKER%"=="" (
  %PY% -m qts autopilot --until %UNTIL%
) else (
  %PY% -m qts autopilot --until %UNTIL% --broker %BROKER% --broker-strategy v5_deep_100
)
pause
