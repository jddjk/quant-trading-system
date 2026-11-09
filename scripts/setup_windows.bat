@echo off
REM One-time setup (Windows): creates a private Python environment in .venv and installs everything.
cd /d "%~dp0\.."
where py >nul 2>nul && (py -3.12 -m venv .venv || py -m venv .venv) || python -m venv .venv
if not exist .venv\Scripts\python.exe (
  echo Could not create the environment. Is Python 3.12 installed with "Add python.exe to PATH" ticked?
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
echo.
echo Setup finished. Next: double-click scripts\autopilot_windows.bat
pause
