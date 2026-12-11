# ollama-guard.ps1 — Ollama 11434 自愈守护
# 探端口 → 连不上就拉起 ollama app.exe → 等待 API 就绪（最多 120 秒）
# 由计划任务 OpenClaw-Ollama-Guard 每 5 分钟调用；由 start-openclaw.ps1 在网关启动后调用一次。
$ErrorActionPreference = 'SilentlyContinue'
$Log = 'C:\Users\Elysia\.openclaw\logs\ollama-guard.log'
$AppExe = 'C:\Users\Elysia\AppData\Local\Programs\Ollama\ollama app.exe'

function Write-GuardLog([string]$msg) {
  $line = '{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
  Add-Content -Path $Log -Value $line -Encoding UTF8
  # 日志超过 200KB 就截断保留后半
  if ((Test-Path $Log) -and ((Get-Item $Log).Length -gt 204800)) {
    $tail = Get-Content $Log -Tail 500
    Set-Content -Path $Log -Value $tail -Encoding UTF8
  }
}

# 任何 HTTP 应答（含 4xx/5xx）都算活着；只有连不上才算死。
try {
  $r = Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/version' -TimeoutSec 5 -UseBasicParsing
  exit 0  # 活着，静默退出
} catch {
  if ($_.Exception.Response) { exit 0 }  # 有 HTTP 应答 = 进程在，只是报错，也不动
}

if (-not (Test-Path $AppExe)) {
  Write-GuardLog 'FAIL: ollama app.exe not found at expected path'
  exit 1
}

Write-GuardLog 'DOWN: 11434 not answering, launching ollama app.exe'
Start-Process -FilePath $AppExe -WindowStyle Hidden

$deadline = (Get-Date).AddSeconds(120)
$ok = $false
while ((Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 5
  try {
    $r = Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/version' -TimeoutSec 5 -UseBasicParsing
    if ($r.StatusCode -lt 600) { $ok = $true; break }
  } catch {
    if ($_.Exception.Response) { $ok = $true; break }
  }
}

if ($ok) { Write-GuardLog 'RECOVERED: API answering again' ; exit 0 }
Write-GuardLog 'FAIL: still not answering after 120s'
exit 1