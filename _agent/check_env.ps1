# Checks everything the remote agent needs and reports it. Read-only unless -Install is given.
#   powershell -ExecutionPolicy Bypass -File _agent\check_env.ps1            report only
#   powershell -ExecutionPolicy Bypass -File _agent\check_env.ps1 -Install   also offer to install what is missing (asks first)
param([switch]$Install, [switch]$NoFetch)
. "$PSScriptRoot\lib.ps1"
$critical = 0
Write-Host "`n== QTS agent environment check ($(Get-Date -Format 'yyyy-MM-dd HH:mm')) ==`n"

# 1. Git and the repository
if (Get-Command git -ErrorAction SilentlyContinue) {
    Push-Location $RepoRoot
    $branch = (git rev-parse --abbrev-ref HEAD).Trim()
    if (-not $NoFetch) { git fetch --quiet origin 2>$null }
    $ab = (git rev-list --left-right --count "HEAD...origin/$branch" 2>$null)
    $dirty = @(git status --porcelain).Count
    if ($ab) {
        $ahead, $behind = ($ab -split '\s+')
        $state = 'OK'; if ([int]$behind -gt 0 -or [int]$ahead -gt 0) { $state = 'WARN' }
        Write-Status $state 'repository' "branch $branch, $ahead ahead / $behind behind origin, $dirty changed file(s)"
        if ([int]$behind -gt 0) { Write-Host "         -> run: git pull --ff-only" }
        if ([int]$ahead -gt 0) { Write-Host "         -> local commits not on GitHub yet: git push" }
    } else {
        Write-Status 'WARN' 'repository' "branch $branch has no origin/$branch to compare with"
    }
    $markers = git grep -lE '^(<<<<<<< |>>>>>>> )' -- . ':!*.png' 2>$null
    if ($markers) { Write-Status 'FAIL' 'conflict markers' ("found in: " + ($markers -join ', ')); $critical++ }
    Pop-Location
} else { Write-Status 'FAIL' 'git' 'not installed (https://git-scm.com/downloads)'; $critical++ }

# 2. Python environment
$py = Get-VenvPython
if ($py) {
    $ver = (& $py --version 2>&1)
    $imp = (& $py -c "import pandas, numpy, lightgbm, jax; print('ok')" 2>&1 | Select-Object -Last 1)
    if ($imp -eq 'ok') { Write-Status 'OK' 'python venv' "$ver, core packages import" }
    else { Write-Status 'FAIL' 'python venv' "$ver, import failed: $imp  -> run scripts\setup_windows.bat"; $critical++ }
} else { Write-Status 'FAIL' 'python venv' '.venv missing -> run scripts\setup_windows.bat'; $critical++ }

# 3. Claude desktop app
$appId = Get-DesktopAppId
if ($appId) {
    $run = 'not running'; if (Test-DesktopAppRunning) { $run = 'running' }
    Write-Status 'OK' 'Claude desktop app' "installed, $run"
} else { Write-Status 'WARN' 'Claude desktop app' 'not found (https://claude.ai/download)' }

# 4. Claude Code CLI (for 'claude remote-control')
$cli = Find-ClaudeCli
if ($cli) {
    $v = (& $cli.Path --version 2>&1 | Select-Object -First 1)
    $rc = (& $cli.Path remote-control --help 2>&1 | Out-String) -match 'Remote Control'
    $state = 'OK'; if ($cli.Kind -ne 'PATH') { $state = 'WARN' }
    Write-Status $state 'Claude Code CLI' "$v ($($cli.Kind)); remote-control: $(if ($rc) {'supported'} else {'NOT supported'})"
    if ($cli.Kind -ne 'PATH') { Write-Host "         -> works, but a standalone install keeps it updated: re-run with -Install" }
    $auth = Get-ClaudeLogin $cli.Path
    if ($null -eq $auth) { Write-Status 'WARN' 'Claude CLI sign-in' 'could not read (claude auth status)' }
    elseif ($auth.loggedIn) { Write-Status 'OK' 'Claude CLI sign-in' "signed in ($($auth.authMethod))" }
    else {
        Write-Status 'WARN' 'Claude CLI sign-in' 'NOT signed in: the Remote Control server cannot start (desktop app sessions still work)'
        Write-Host "         -> run: _agent\check_env.bat -Install   (or: claude auth login)"
    }
} else { Write-Status 'WARN' 'Claude Code CLI' 'not found -> re-run with -Install' }

# 5. GitHub CLI (cloud backtests through GitHub Actions)
$gh = Find-Gh
if ($gh) {
    & $gh auth status *> $null
    if ($LASTEXITCODE -eq 0) { Write-Status 'OK' 'GitHub CLI' 'installed and signed in' }
    else { Write-Status 'WARN' 'GitHub CLI' 'installed but not signed in -> run: gh auth login' }
} else { Write-Status 'WARN' 'GitHub CLI' 'not installed (needed only for cloud backtests) -> re-run with -Install' }

# 6. Sleep settings: the PC must stay awake for remote control
$q = powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE 2>$null | Out-String
$hex = [regex]::Matches($q, '0x[0-9a-fA-F]{8}') | ForEach-Object { $_.Value }
if ($hex.Count -ge 2) {
    $ac = [Convert]::ToInt32($hex[$hex.Count - 2], 16)
    if ($ac -eq 0) { Write-Status 'OK' 'sleep (plugged in)' 'never' }
    else { Write-Status 'WARN' 'sleep (plugged in)' "after $([int]($ac/60)) min -> Settings > System > Power > Sleep: Never (the runner also holds the PC awake while it runs)" }
} else { Write-Status 'INFO' 'sleep (plugged in)' 'could not read; set Sleep to Never when plugged in' }

# 7. Background backtest loop
$pidFile = Join-Path (Get-StateDir) 'loop.pid'
$loopPid = $null; if (Test-Path $pidFile) { $loopPid = (Get-Content $pidFile -Raw).Trim() }
if ($loopPid -and (Get-Process -Id $loopPid -ErrorAction SilentlyContinue)) { Write-Status 'OK' 'backtest loop' "running (pid $loopPid)" }
else { Write-Status 'INFO' 'backtest loop' 'not running (start_runner.bat starts it)' }
$latest = Join-Path (Get-StateDir) 'LATEST.md'
if (Test-Path $latest) { Write-Status 'INFO' 'last validation' (Get-Content $latest -TotalCount 3 | Select-Object -Last 1) }

# Optional installs, each confirmed
if ($Install) {
    Write-Host ''
    if (-not $cli -or $cli.Kind -ne 'PATH') {
        if ((Read-Host 'Install the Claude Code CLI with the official installer (irm https://claude.ai/install.ps1 | iex)? [y/N]') -eq 'y') {
            Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
            Write-Host 'Open a new terminal so PATH picks it up, then sign in once by running: claude'
        }
    }
    $cli = Find-ClaudeCli
    if ($cli) {
        $auth = Get-ClaudeLogin $cli.Path
        if ($auth -and -not $auth.loggedIn) {
            if ((Read-Host 'Sign the Claude Code CLI in to your Claude account now (opens the browser)? [y/N]') -eq 'y') {
                & $cli.Path auth login --claudeai
                $auth = Get-ClaudeLogin $cli.Path
                if ($auth -and $auth.loggedIn) { Write-Status 'OK' 'Claude CLI sign-in' 'signed in' }
                else { Write-Status 'WARN' 'Claude CLI sign-in' 'still not signed in' }
            }
        }
    }
    if (-not $gh) {
        if ((Read-Host 'Install the GitHub CLI with winget (winget install --id GitHub.cli -e)? [y/N]') -eq 'y') {
            winget install --id GitHub.cli -e
            Write-Host 'Then sign in once: gh auth login'
        }
    }
}

Write-Host ''
if ($critical -gt 0) { Write-Host "$critical critical problem(s): fix them before starting the runner." -ForegroundColor Red; exit 1 }
Write-Host 'Environment is usable.' -ForegroundColor Green
exit 0
