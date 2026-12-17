# Starts the remote agent on this PC (start_runner.bat calls this):
#   1. environment check (stops on critical problems)
#   2. Claude desktop app (its sessions connect to Remote Control: claude.ai/code and the Claude mobile app)
#   3. background backtest loop in its own minimized window (local validation of committed code)
#   4. 'claude remote-control' server in this window: lets you start NEW sessions in this repo from your phone
param([switch]$NoLoop, [switch]$NoRemote, [switch]$NoApp, [switch]$Pull)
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
if ($NoRemote) { Write-Host 'Remote Control server skipped (-NoRemote). Desktop app sessions can still be reached.'; exit 0 }
$cli = Find-ClaudeCli
if (-not $cli) {
    Write-Host 'No Claude Code CLI found: only desktop-app sessions are reachable remotely. Install: _agent\check_env.ps1 -Install' -ForegroundColor Yellow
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
        Write-Host 'Remote Control server skipped. Desktop app sessions can still be reached. Sign in later: _agent\check_env.bat -Install'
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
        Write-Host 'This folder is already reachable remotely through the Claude desktop app (Remote Control is on there).' -ForegroundColor Green
        Write-Host 'Nothing more is needed: open claude.ai/code or the Claude mobile app and use this PC''s sessions.'
        Write-Host 'Only if you want the CLI server instead: turn Remote Control off for this folder''s sessions in the app,'
        Write-Host 'then run start_runner.bat again. The backtest loop keeps running in its own window.'
        break
    }
    Write-Host "Remote Control exited with code $LASTEXITCODE. Restarting in 30 s (Ctrl+C to stop) ..." -ForegroundColor Yellow
    Start-Sleep -Seconds 30
}
