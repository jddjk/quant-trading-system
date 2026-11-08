@echo off
REM QTS autopilot launcher (Windows). Usage: double-click, or: scripts\autopilot_windows.bat 2027-05-07
REM Data and accounts go to %USERPROFILE%\QTS. Close this window (or Ctrl+C) to stop.
cd /d "%~dp0\.."
set UNTIL=%1
if "%UNTIL%"=="" set /p UNTIL=Run paper trading until which date (YYYY-MM-DD)?:
git pull --ff-only 2>nul
python -m qts autopilot --until %UNTIL%
pause
