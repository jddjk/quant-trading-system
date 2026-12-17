# Stops the background backtest loop (by the pid it recorded) and its running python child, nothing else.
. "$PSScriptRoot\lib.ps1"
$pidFile = Join-Path (Get-StateDir) 'loop.pid'
if (-not (Test-Path $pidFile)) { Write-Host 'Backtest loop is not running.'; exit 0 }
$loopPid = [int](Get-Content $pidFile -Raw).Trim()
$proc = Get-Process -Id $loopPid -ErrorAction SilentlyContinue
if (-not $proc) { Write-Host 'Backtest loop is not running.'; Remove-Item $pidFile; exit 0 }
Get-CimInstance Win32_Process -Filter "ParentProcessId=$loopPid" | ForEach-Object {
    Write-Host "Stopping child $($_.Name) (pid $($_.ProcessId))"; Stop-Process -Id $_.ProcessId -Force -Confirm:$false
}
Stop-Process -Id $loopPid -Force -Confirm:$false
Remove-Item $pidFile
Write-Host "Backtest loop stopped (pid $loopPid)."
