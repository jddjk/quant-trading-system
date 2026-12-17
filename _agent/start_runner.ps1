# Starts the remote agent on this PC (start_runner.bat calls this). Remote access goes through the Claude
# desktop app (Remote Control: claude.ai/code and the Claude mobile app reach this PC's sessions).
#   1. environment check (stops on critical problems)
#   2. Claude desktop app: started if it is not running (it is the remote bridge, keep it open)
#   3. background backtest loop in its own minimized window (local validation; also keeps the PC awake)
#   4. -CliServer only: a 'claude remote-control' server in this window, as a fallback when the desktop app
#      is not used (turn "Connect new sessions to Remote Control" off in the app first, or it is refused)
param([switch]$NoLoop, [switch]$NoApp, [switch]$Pull, [switch]$CliServer)
. "$PSScriptRoot\lib.ps1"
$cfg = Get-AgentConfig
Set-Location $RepoRoot
$Host.UI.RawUI.WindowTitle = 'QTS agent runner'

if ($Pull) {
    $dirty = @(git status --porcelain).Count
    if ($dirty -eq 0) { git pull --ff-only } else { Write-Host "Skipping pull: $dirty uncommitted change(s)." -ForegroundColor Yellow }
}

& "$PSScriptRoot\check_env.ps1"
if ($LASTEXITCODE -ne 0) { Write-Host 'Fix the problems above, then run start_runner.bat again.'; exit 1 }

if (-not $NoApp) {
    if (Test-DesktopAppRunning) { Write-Host 'Claude desktop app: already running.' }
    else {
        $id = Get-DesktopAppId
        if ($id) { Start-Process explorer.exe "shell:AppsFolder\$id"; Write-Host 'Claude desktop app: started.' }
    }
}

if (-not $NoLoop) {
    $pidFile = Join-Path (Get-StateDir) 'loop.pid'
    $running = $false
    if (Test-Path $pidFile) { $p = (Get-Content $pidFile -Raw).Trim(); $running = [bool](Get-Process -Id $p -ErrorAction SilentlyContinue) }
    if ($running) { Write-Host "Backtest loop: already running (pid $p)." }
    else {
        Start-Process powershell.exe -WindowStyle Minimized -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass',
            '-NoExit', '-File', "`"$PSScriptRoot\backtest_loop.ps1`"")
        Write-Host "Backtest loop: started in a minimized window. Results: $((Get-AgentConfig).state_dir)\LATEST.md"
    }
}

Enable-KeepAwake
if (-not $CliServer) {
    $appOk = Test-DesktopAppRunning
    $loopPid = $null; $pf = Join-Path (Get-StateDir) 'loop.pid'
    if (Test-Path $pf) { $loopPid = (Get-Content $pf -Raw).Trim() }
    Write-Host ''
    Write-Host '== Ready for remote work ==' -ForegroundColor Cyan
    if ($appOk) { Write-Status 'OK' 'remote bridge' 'Claude desktop app is running: keep it open while you are away' }
    else { Write-Status 'WARN' 'remote bridge' 'Claude desktop app is not running yet: open it (Start menu > Claude)' }
    if ($NoLoop) { Write-Status 'INFO' 'backtest loop' 'not started (-NoLoop)' }
    else { Write-Status 'OK' 'backtest loop' "running in its own minimized window; results: $((Get-AgentConfig).state_dir)\LATEST.md" }
    Write-Host ''
    Write-Host 'From outside: Claude mobile app (Code) or claude.ai/code -> this PC''s sessions in quant-trading-system.'
    Write-Host 'Keep the PC on and plugged in, the desktop app open, and a laptop lid open.'
    Write-Host 'If the phone does not list this folder, open one session in this folder in the desktop app once.'
    Write-Host 'This window can be closed; stop the loop with _agent\stop_runner.bat.'
    exit 0
}

# ---- fallback: CLI Remote Control server (-CliServer) ----
$cli = Find-ClaudeCli
if (-not $cli) {
    Write-Host 'No Claude Code CLI found. Install: _agent\check_env.ps1 -Install' -ForegroundColor Yellow
    exit 0
}
$auth = Get-ClaudeLogin $cli.Path
if ($auth -and -not $auth.loggedIn) {
    Write-Host ''
    Write-Host 'The Claude Code CLI is not signed in, so the Remote Control server cannot start.' -ForegroundColor Yellow
    if ((Read-Host 'Sign in now with your Claude account (opens the browser)? [y/N]') -eq 'y') {
        & $cli.Path auth login --claudeai
        $auth = Get-ClaudeLogin $cli.Path
    }
    if (-not ($auth -and $auth.loggedIn)) {
        Write-Host 'CLI server not started. Sign in later: _agent\check_env.bat -Install'
        exit 0
    }
}
Write-Host ''
Write-Host "Remote Control server '$($cfg.remote_control_name)' for $RepoRoot" -ForegroundColor Cyan
Write-Host 'Open claude.ai/code or the Claude app on your phone and pick this session. Keep this window open.'
Write-Host ''
while ($true) {
    & $cli.Path remote-control --name $cfg.remote_control_name
    if ($LASTEXITCODE -eq 69) {
        # The desktop app already serves this folder over Remote Control; a second server is refused.
        Write-Host ''
        Write-Host 'The Claude desktop app already serves this folder over Remote Control, so the CLI server is refused.' -ForegroundColor Green
        Write-Host 'Remote access already works through the app. To use the CLI server instead, turn'
        Write-Host '"Connect new sessions to Remote Control" off in the app (and Remote Control off on its sessions here).'
        break
    }
    Write-Host "Remote Control exited with code $LASTEXITCODE. Restarting in 30 s (Ctrl+C to stop) ..." -ForegroundColor Yellow
    Start-Sleep -Seconds 30
}
