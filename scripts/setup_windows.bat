@echo off
REM One-time setup (Windows): creates a private Python environment in .venv and installs everything.
REM Uses Python 3.12 or 3.13 only (newer versions are not yet supported by all required packages).
setlocal
cd /d "%~dp0\.."
echo Project folder: %CD%
echo %CD% | find /i "OneDrive" >nul
if not errorlevel 1 (
  echo.
  echo WARNING: this folder is inside OneDrive. OneDrive can lock or offload the thousands of files in
  echo the Python environment and break it. Recommended: clone the repository to C:\dev instead.
  echo.
  choice /m "Continue anyway"
  if errorlevel 2 exit /b 1
)
set PYV=
py -3.12 --version >nul 2>nul && set PYV=-3.12
if "%PYV%"=="" py -3.13 --version >nul 2>nul && set PYV=-3.13
if "%PYV%"=="" (
  echo.
  echo Python 3.12 or 3.13 was not found. Install Python 3.13 ^(64-bit Windows installer^) from
  echo https://www.python.org/downloads/windows/  and tick "Add python.exe to PATH", then run this again.
  echo ^(Other Python versions can stay installed.^)
  pause
  exit /b 1
)
echo Using Python %PYV%
if exist .venv (
  echo Removing the old environment...
  rmdir /s /q .venv
)
py %PYV% -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install --upgrade pip || goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe -c "import numpy, pandas, scipy, lightgbm, cvxpy, sklearn, yfinance, jax, flax, streamlit; print('All packages OK')" || goto fail
echo.
echo Setup finished. Next: double-click scripts\autopilot_windows.bat
pause
exit /b 0
:fail
echo.
echo Setup FAILED. Please copy the last messages above and send them.
pause
exit /b 1
