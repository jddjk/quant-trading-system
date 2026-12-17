# Long research runs on this PC: global-macro signal stacking, options extension, macro regimes for stocks.
#
#   research.bat                      start the default job set in a minimized window and return
#   research.bat -Foreground          run here and wait (prints progress)
#   research.bat -Grid huge -Jobs 8   bigger parameter grid (see qts/gmacro/experiment.py)
#   research.bat -Job options         one job only: gmacro | options | equity | all
#   research.bat -Status              is a run going? where is the last result?
#   research.bat -Stop                stop the run this script started (and its worker processes)
#
# Code: a git worktree of origin/main under <research dir>\src (your checkout is not touched; use -Here to run the
# code in this checkout instead). Data cache and outputs: <research dir> (QTS_HOME), one folder per run under
# runs\<timestamp>, newest summary copied to LATEST_GMACRO.md / LATEST_OPTIONS.md. Settings: agent_config.json "research".
param(
    [ValidateSet('all', 'gmacro', 'options', 'equity')][string]$Job = 'all',
    [ValidateSet('', 'quick', 'full', 'huge')][string]$Grid = '',
    [int]$Jobs = 0,
    [switch]$Here,
    [switch]$Foreground,
    [switch]$Status,
    [switch]$Stop
)
. "$PSScriptRoot\lib.ps1"
$cfg = Get-AgentConfig
$rc = $cfg.research
$ResearchDir = [Environment]::ExpandEnvironmentVariables($rc.dir)
if (-not $Grid) { $Grid = $rc.grid }
if ($Jobs -le 0) { $Jobs = [int]$rc.jobs }
New-Item -ItemType Directory -Force $ResearchDir | Out-Null
$pidFile = Join-Path $ResearchDir 'research.pid'

function Get-RunningPid {
    if (-not (Test-Path $pidFile)) { return $null }
    $p = [int](Get-Content $pidFile -Raw).Trim()
    if (Get-Process -Id $p -ErrorAction SilentlyContinue) { return $p }
    return $null
}

if ($Status) {
    $p = Get-RunningPid
    if ($p) { Write-Host "Research run in progress (pid $p)." } else { Write-Host 'No research run in progress.' }
    $last = Join-Path $ResearchDir 'LATEST.txt'
    if (Test-Path $last) { Write-Host "Last run: $((Get-Content $last -Raw).Trim())" }
    $log = Get-ChildItem (Join-Path $ResearchDir 'runs') -Filter run.log -Recurse -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($log) { Write-Host "--- $($log.FullName)"; Get-Content $log.FullName -Tail 8 }
    exit 0
}

if ($Stop) {
    $p = Get-RunningPid
    if (-not $p) { Write-Host 'No research run in progress.'; exit 0 }
    & taskkill.exe /PID $p /T /F | Out-Null          # the run, its python process and the worker pool
    Remove-Item $pidFile -ErrorAction SilentlyContinue
    Write-Host "Research run stopped (pid $p)."
    exit 0
}

if (-not $Foreground) {
    $p = Get-RunningPid
    if ($p) { Write-Host "A research run is already in progress (pid $p). Use -Status or -Stop."; exit 0 }
    $a = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-NoExit', '-File', "`"$PSCommandPath`"", '-Foreground',
        '-Job', $Job, '-Grid', $Grid, '-Jobs', $Jobs)
    if ($Here) { $a += '-Here' }
    Start-Process powershell.exe -WindowStyle Minimized -ArgumentList $a
    Write-Host "Research run started in a minimized window (job $Job, grid $Grid, $Jobs workers)."
    Write-Host "Progress: _agent\research.bat -Status    Results: $ResearchDir\LATEST_GMACRO.md"
    exit 0
}

# ---------------------------------------------------------------------------------------------- foreground run
if (Get-RunningPid) { Write-Host 'A research run is already in progress.'; exit 1 }
Set-Content -Path $pidFile -Value $PID -Encoding ascii
$host.UI.RawUI.WindowTitle = "QTS research ($Job, $Grid)"
Enable-KeepAwake
$py = Get-VenvPython
if (-not $py) { Write-Host 'No .venv found: run scripts\setup_windows.bat first.'; Remove-Item $pidFile; exit 1 }

if ($Here) { $src = $RepoRoot }
else {
    $src = Join-Path $ResearchDir 'src'
    git -C $RepoRoot fetch -q origin 2>$null
    if (-not (Test-Path (Join-Path $src '.git'))) {
        git -C $RepoRoot worktree prune 2>$null
        git -C $RepoRoot worktree add --detach $src origin/main 2>&1 | Out-Null
    } else {
        git -C $src checkout --detach --force origin/main 2>&1 | Out-Null
        git -C $src clean -fdq 2>&1 | Out-Null
    }
}
$sha = (git -C $src rev-parse --short HEAD).Trim()
$out = Join-Path $ResearchDir ("runs\" + (Get-Date -Format 'yyyyMMdd-HHmm'))
New-Item -ItemType Directory -Force $out | Out-Null
$log = Join-Path $out 'run.log'
"started $(Get-Date -Format s)  commit $sha  job $Job  grid $Grid  workers $Jobs" | Set-Content $log -Encoding utf8
$env:QTS_HOME = $ResearchDir
$env:PYTHONPATH = $src
$env:PYTHONWARNINGS = 'ignore'

function Invoke-Step([string]$name, [string[]]$pyArgs) {
    Write-Host "== $name"
    "== $name $(Get-Date -Format s)" | Add-Content $log -Encoding utf8
    $errFile = Join-Path $out "$name.stderr.txt"
    & $py @pyArgs 2> $errFile | ForEach-Object { Write-Host $_; $_ | Add-Content $log -Encoding utf8 }
    $code = $LASTEXITCODE
    "-- $name exit $code" | Add-Content $log -Encoding utf8
    if ($code -ne 0) { Get-Content $errFile -Tail 20 | Add-Content $log -Encoding utf8 }
    return $code
}

Push-Location $src
$failed = @()
try {
    if ($Job -in 'all', 'gmacro') {
        if ((Invoke-Step 'gmacro' @('-m', 'qts.gmacro.experiment', '--grid', $Grid, '--jobs', "$Jobs", '--out', $out)) -ne 0) { $failed += 'gmacro' }
    }
    if ($Job -in 'all', 'options') {
        if ((Invoke-Step 'options' @('-m', 'qts.gmacro.options', '--out', $out)) -ne 0) { $failed += 'options' }
    }
    if ($Job -in 'all', 'equity') {
        if ((Invoke-Step 'equity' @('-m', 'qts.gmacro.equity_regime', '--out', $out)) -ne 0) { $failed += 'equity' }
    }
} finally {
    Pop-Location
    Remove-Item $pidFile -ErrorAction SilentlyContinue
}
foreach ($f in @(@('GMACRO_RESULTS.md', 'LATEST_GMACRO.md'), @('OPTIONS_RESULTS.md', 'LATEST_OPTIONS.md'))) {
    $p = Join-Path $out $f[0]
    if (Test-Path $p) { Copy-Item $p (Join-Path $ResearchDir $f[1]) -Force }
}
$verdict = if ($failed.Count) { "FAILED: $($failed -join ', ')" } else { 'OK' }
"$out  ($verdict, commit $sha, finished $(Get-Date -Format s))" | Set-Content (Join-Path $ResearchDir 'LATEST.txt') -Encoding utf8
"finished $(Get-Date -Format s)  $verdict" | Add-Content $log -Encoding utf8
Write-Host "Done ($verdict): $out"
