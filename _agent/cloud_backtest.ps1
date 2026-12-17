# Heavy backtests in the cloud (GitHub Actions 'backtest' workflow, up to 3 h on GitHub's machines).
# The workflow commits its reports to reports/ on GitHub: pull afterwards (git pull --ff-only).
#   powershell -ExecutionPolicy Bypass -File _agent\cloud_backtest.ps1                         all strategies from 2016
#   powershell -ExecutionPolicy Bypass -File _agent\cloud_backtest.ps1 -Strategies v7_deep_fee,v8_mix_stocks_tqqq -Start 2010-01-04 -Watch
param([string]$Strategies = '', [string]$Start = '2016-01-04', [string]$Ref = 'main', [switch]$Watch)
. "$PSScriptRoot\lib.ps1"
$cfg = Get-AgentConfig
$gh = Find-Gh
if (-not $gh) { Write-Host 'GitHub CLI not installed: run _agent\check_env.ps1 -Install, then gh auth login'; exit 1 }
Set-Location $RepoRoot
$ahead = (git rev-list --count "origin/$Ref..$Ref" 2>$null)
if ($ahead -and [int]$ahead -gt 0) { Write-Host "Note: $ahead local commit(s) on $Ref are not pushed; the cloud runs GitHub's $Ref." -ForegroundColor Yellow }
& $gh workflow run $cfg.cloud_workflow --ref $Ref -f "start=$Start" -f "strategies=$Strategies"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Started $($cfg.cloud_workflow) on $Ref (start=$Start, strategies=$(if ($Strategies) {$Strategies} else {'all'}))."
Start-Sleep -Seconds 5
& $gh run list --workflow $cfg.cloud_workflow --limit 1
if ($Watch) {
    $id = (& $gh run list --workflow $cfg.cloud_workflow --limit 1 --json databaseId --jq '.[0].databaseId')
    & $gh run watch $id --exit-status
}
