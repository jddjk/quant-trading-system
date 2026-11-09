@echo off
REM Opens the QTS dashboard in your browser (http://localhost:8501). Close this window to stop it.
cd /d "%~dp0\.."
set PY=python
if exist .venv\Scripts\python.exe set PY=.venv\Scripts\python.exe
%PY% -m qts gui
pause
