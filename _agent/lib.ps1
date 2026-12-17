# Shared helpers for the _agent scripts (Windows PowerShell 5.1 compatible, ASCII only).

$AgentDir = $PSScriptRoot
$RepoRoot = Split-Path -Parent $AgentDir

function Get-AgentConfig {
    $cfg = Get-Content (Join-Path $AgentDir 'agent_config.json') -Raw | ConvertFrom-Json
    $cfg.state_dir = [Environment]::ExpandEnvironmentVariables($cfg.state_dir)
    return $cfg
}

function Get-StateDir {
    $d = (Get-AgentConfig).state_dir
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Force $d | Out-Null }
    return $d
}

function Get-VenvPython {
    $py = Join-Path $RepoRoot '.venv\Scripts\python.exe'
    if (Test-Path $py) { return $py }
    return $null
}

# Claude Code CLI: PATH first, then the native installer location, then the copy bundled with the desktop app.
function Find-ClaudeCli {
    $c = Get-Command claude -ErrorAction SilentlyContinue | Where-Object { $_.CommandType -eq 'Application' } | Select-Object -First 1
    if ($c) { return @{ Path = $c.Source; Kind = 'PATH' } }
    $native = Join-Path $env:USERPROFILE '.local\bin\claude.exe'
    if (Test-Path $native) { return @{ Path = $native; Kind = 'native install (not on PATH)' } }
    $root = Join-Path $env:LOCALAPPDATA 'Claude-Data'
    if (Test-Path $root) {
        $best = Get-ChildItem -Path $root -Filter claude.exe -Recurse -Depth 4 -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -match '\\claude-code\\(\d+(\.\d+)+)\\' } |
            Sort-Object { [version]([regex]::Match($_.FullName, '\\claude-code\\(\d+(\.\d+)+)\\').Groups[1].Value) } -Descending |
            Select-Object -First 1
        if ($best) { return @{ Path = $best.FullName; Kind = 'bundled with the desktop app' } }
    }
    return $null
}

# Sign-in state of a Claude Code CLI ('claude auth status' JSON); $null if it cannot be read.
function Get-ClaudeLogin([string]$cliPath) {
    try {
        $json = (& $cliPath auth status 2>$null | Out-String)
        return ($json | ConvertFrom-Json)
    } catch { return $null }
}

function Find-Gh {
    $c = Get-Command gh -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { return $c.Source }
    $p = Join-Path $env:ProgramFiles 'GitHub CLI\gh.exe'
    if (Test-Path $p) { return $p }
    return $null
}

function Get-DesktopAppId {
    $a = Get-StartApps -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq 'Claude' } | Select-Object -First 1
    if ($a) { return $a.AppID }
    return $null
}

function Test-DesktopAppRunning {
    $p = Get-Process -Name claude -ErrorAction SilentlyContinue | Where-Object { $_.Path -and $_.Path -notmatch '\\claude-code\\' }
    return [bool]$p
}

function Write-Status([string]$state, [string]$name, [string]$detail) {
    $color = @{ OK = 'Green'; WARN = 'Yellow'; FAIL = 'Red'; INFO = 'Cyan' }[$state]
    Write-Host ("[{0,-4}] " -f $state) -ForegroundColor $color -NoNewline
    Write-Host ("{0,-22} {1}" -f $name, $detail)
}

# Keep Windows from idle-sleeping while the calling process runs (same call qts autopilot uses).
function Enable-KeepAwake {
    Add-Type -Namespace QtsAgent -Name Power -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
'@ -ErrorAction SilentlyContinue
    [QtsAgent.Power]::SetThreadExecutionState([uint32]2147483649) | Out-Null   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
}
