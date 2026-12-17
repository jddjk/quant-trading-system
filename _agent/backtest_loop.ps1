# Continuous local validation: tests + walk-forward backtests of committed code, compared run to run.
#
# It never touches your working copy: each run checks the configured ref (default: main) out into a separate
# git worktree under the state folder (%USERPROFILE%\QTS\agent\src) and runs there. Results:
#   %USERPROFILE%\QTS\agent\LATEST.md          latest verdict (tests, metrics, regressions vs previous run)
#   %USERPROFILE%\QTS\agent\history.csv        one row per strategy per run
#   %USERPROFILE%\QTS\agent\runs\<time>_<sha>\  logs and the COMPARE report of that run
#
#   powershell -ExecutionPolicy Bypass -File _agent\backtest_loop.ps1          loop forever (start_runner.bat does this)
#   powershell -ExecutionPolicy Bypass -File _agent\backtest_loop.ps1 -Once    one validation now, then exit
#   ... -Once -Force -Strategies v7_deep_fee,base_regime_qqq -NoTests          ad-hoc run
param([switch]$Once, [switch]$Force, [string]$Strategies = '', [switch]$NoTests)
. "$PSScriptRoot\lib.ps1"
$cfg = Get-AgentConfig
$state = Get-StateDir
$src = Join-Path $state 'src'
$runsRoot = Join-Path $state 'runs'
$logFile = Join-Path $state 'loop.log'
$pidFile = Join-Path $state 'loop.pid'
$lastFile = Join-Path $state 'last_run.json'
New-Item -ItemType Directory -Force $runsRoot | Out-Null

function Write-Log([string]$msg) {
    $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $msg"
    Write-Host $line
    Add-Content -Path $logFile -Value $line -Encoding UTF8
}

$py = Get-VenvPython
if (-not $py) { Write-Log 'ERROR: .venv missing; run scripts\setup_windows.bat'; exit 1 }

# Single instance (a -Once run may still start while the loop is idle: it waits for the lock)
if (-not $Once) {
    if (Test-Path $pidFile) {
        $old = (Get-Content $pidFile -Raw).Trim()
        if ($old -and $old -ne "$PID" -and (Get-Process -Id $old -ErrorAction SilentlyContinue)) {
            Write-Log "Another backtest loop is already running (pid $old). Exiting."; exit 0
        }
    }
    Set-Content -Path $pidFile -Value $PID
}
$lockFile = Join-Path $state 'run.lock'

function Invoke-Logged([string]$name, [string[]]$arguments, [string]$runDir) {
    $out = Join-Path $runDir "$name.log"; $err = Join-Path $runDir "$name.err.log"
    $p = Start-Process -FilePath $py -ArgumentList $arguments -WorkingDirectory $src -NoNewWindow -Wait -PassThru `
        -RedirectStandardOutput $out -RedirectStandardError $err
    return $p.ExitCode
}

function Update-Worktree([string]$sha) {
    if (-not (Test-Path (Join-Path $src '.git'))) {
        git -C $RepoRoot worktree prune 2>$null
        git -C $RepoRoot worktree add --detach $src $sha 2>&1 | Out-Null
    } else {
        git -C $src checkout --detach --force $sha 2>&1 | Out-Null
        git -C $src clean -fdq 2>&1 | Out-Null          # keeps ignored files such as the .cache data download
    }
    return ((git -C $src rev-parse HEAD).Trim() -eq $sha)
}

function Invoke-Validation([string]$sha) {
    $strats = $Strategies
    if (-not $strats) { $strats = ($cfg.strategies -join ',') }
    $runDir = Join-Path $runsRoot ("{0}_{1}" -f (Get-Date -Format 'yyyyMMdd-HHmm'), $sha.Substring(0, 7))
    New-Item -ItemType Directory -Force $runDir | Out-Null
    Write-Log "Validation of $($cfg.validate_ref) @ $($sha.Substring(0,7)) -> $runDir"
    if (-not (Update-Worktree $sha)) { Write-Log 'ERROR: could not check out the worktree'; return }

    $env:PYTHONUNBUFFERED = '1'; $env:PYTHONIOENCODING = 'utf-8'; $env:MPLBACKEND = 'Agg'
    $testsCode = -1
    if ($cfg.run_tests -and -not $NoTests) {
        Write-Log 'pytest ...'
        $testsCode = Invoke-Logged 'tests' @('-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'tests') $runDir
        Write-Log "pytest exit code $testsCode"
    }
    Write-Log "backtest compare: $strats (from $($cfg.backtest_start)) ..."
    $t0 = Get-Date
    $btCode = Invoke-Logged 'compare' @('-m', 'qts', 'compare', '--strategies', $strats, '--start', $cfg.backtest_start) $runDir
    Write-Log ("compare exit code {0} after {1:N0} min" -f $btCode, ((Get-Date) - $t0).TotalMinutes)
    foreach ($f in 'COMPARE.md', 'compare_stats.csv', 'compare_equity.png') {
        $p = Join-Path $src "reports\$f"
        if (Test-Path $p) { Copy-Item $p $runDir }
    }
    & $py (Join-Path $AgentDir 'summarize_run.py') --run-dir $runDir --runs-root $runsRoot --state $state `
        --sha $sha --ref $cfg.validate_ref --tests-code $testsCode --backtest-code $btCode `
        --sharpe-drop $cfg.regression_sharpe_drop --maxdd-worse $cfg.regression_maxdd_worse
    # an ad-hoc -Strategies run does not count as the scheduled validation of this commit
    if (-not $Strategies) { @{ sha = $sha; time = (Get-Date).ToString('o') } | ConvertTo-Json | Set-Content $lastFile }
}

Write-Log "Backtest loop started (pid $PID); ref=$($cfg.validate_ref), every $($cfg.interval_hours) h or when a commit changes qts/, tests/ or requirements.txt"
while ($true) {
    Enable-KeepAwake
    try {
        if ($cfg.fetch_before_validate) { git -C $RepoRoot fetch --quiet origin 2>$null }
        $sha = (git -C $RepoRoot rev-parse $cfg.validate_ref 2>$null)
        if (-not $sha) { Write-Log "ERROR: cannot resolve ref '$($cfg.validate_ref)'" }
        else {
            $sha = $sha.Trim()
            $due = $Force
            if (-not $due) {
                if (-not (Test-Path $lastFile)) { $due = $true }
                else {
                    $last = Get-Content $lastFile -Raw | ConvertFrom-Json
                    $age = ((Get-Date) - [datetime]$last.time).TotalHours
                    # a new commit triggers a run only if it changes code; paper-bot and docs commits wait for the interval
                    $codeChanged = $false
                    if ($last.sha -ne $sha) {
                        git -C $RepoRoot diff --quiet $last.sha $sha -- qts tests requirements.txt 2>$null
                        $codeChanged = ($LASTEXITCODE -ne 0)
                    }
                    $due = $codeChanged -or ($age -ge $cfg.interval_hours)
                }
            }
            if ($due) {
                $lock = $null
                while (-not $lock) {
                    try { $lock = [System.IO.File]::Open($lockFile, 'OpenOrCreate', 'ReadWrite', 'None') }
                    catch { Write-Log 'Another validation is running; waiting ...'; Start-Sleep -Seconds 60 }
                }
                try { Invoke-Validation $sha } finally { $lock.Close() }
            } elseif ($Once) { Write-Log "Already validated $($sha.Substring(0,7)) recently; use -Force to run anyway" }
        }
    } catch { Write-Log "ERROR: $($_.Exception.Message)" }
    if ($Once) { break }
    Start-Sleep -Seconds 600
}
