@echo off
REM Environment check for the remote agent. Add -Install to be offered installs of what is missing.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0check_env.ps1" %*
pause
