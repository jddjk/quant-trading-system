@echo off
rem Long research runs (global macro stacking, options). Options: -Foreground -Status -Stop -Grid quick^|full^|huge -Job all^|gmacro^|options^|equity -Jobs N
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0research.ps1" %*
