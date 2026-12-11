# Starts the OpenClaw gateway if needed, then opens the dashboard.
# Desktop shortcut "启动 OpenClaw" points here.

param(
    [string]$Url = 'http://127.0.0.1:18789/',
    [string]$TaskName = 'OpenClaw Gateway',
    [int]$MaxWaitSec = 600,
    [switch]$NoBrowser
)

function Test-Gateway {
    # Any HTTP status means something is serving. 000-ish (no response) means not up.
    try {
        $null = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 10
        return $true
    } catch [System.Net.WebException] {
        # A status response (even 401/500) still proves the gateway is alive.
        return [bool]$_.Exception.Response
    } catch {
        return $false
    }
}

function Open-Dashboard {
    if (-not $NoBrowser) { Start-Process $Url }
}

function Ensure-Ollama {
    # Local models (active-memory, llm-task, memory search bge-m3) depend on Ollama.
    # The 5-min OpenClaw-Ollama-Guard task also covers this; this just avoids a
    # window of dead local inference right after (re)login.
    $guard = Join-Path $env:USERPROFILE '.openclaw\ollama-guard.ps1'
    if (Test-Path $guard) {
        try { & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $guard | Out-Null } catch { }
    }
}

if (Test-Gateway) {
    Write-Host 'OpenClaw gateway is already running.'
    Ensure-Ollama
    Open-Dashboard
    exit 0
}

# A gateway process already booting (or a task already Running) will reach the
# port on its own. Starting a second supervisor makes the port fight and slows
# both down, so wait instead.
# Note: the task State reads Ready even when the gateway is healthy, because it
# can be started by login or an auto-update rather than by schtasks -- so the
# process check is the one that actually tells whether something is coming up.
$state = (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue).State
$booting = @(Get-CimInstance Win32_Process -Filter "Name='node.exe'" |
    Where-Object { $_.CommandLine -match 'index[.]js gateway' }).Count -gt 0

if ($state -eq 'Running' -or $booting) {
    Write-Host 'The gateway is already starting up; waiting...'
} else {
    Write-Host 'Starting OpenClaw gateway...'
    try {
        Start-ScheduledTask -TaskName $TaskName
    } catch {
        # Task missing or unstartable: launch the hidden launcher directly, but
        # only if nothing began serving in the meantime.
        if (-not (Test-Gateway)) {
            Start-Process wscript.exe -ArgumentList "`"$env:USERPROFILE\.openclaw\gateway.vbs`""
        }
    }
}

# A cold start on this machine takes 2-7 minutes.
$deadline = (Get-Date).AddSeconds($MaxWaitSec)
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 5
    if (Test-Gateway) {
        Write-Host 'Gateway is up.'
        Ensure-Ollama
        Open-Dashboard
        exit 0
    }
    $left = [int]($deadline - (Get-Date)).TotalSeconds
    Write-Host ("  waiting... {0}s left" -f [Math]::Max($left, 0))
}

Write-Host "OpenClaw gateway did not answer on $Url within $MaxWaitSec seconds."
Write-Host 'It may still be booting -- try again in a minute, or repair with: openclaw gateway restart'
Write-Host 'Logs: openclaw logs --limit 50'
if (-not $NoBrowser) { Read-Host 'Press Enter to close' }
exit 1
