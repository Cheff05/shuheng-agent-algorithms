@echo off
rem OpenClaw Gateway
set "HOME=C:\Users\Elysia"
set "TMPDIR=C:\Users\Elysia\AppData\Local\Temp"
set "NODE_OPTIONS="
set "OPENCLAW_GATEWAY_PORT=18789"
set "OPENCLAW_SYSTEMD_UNIT=openclaw-gateway.service"
set "OPENCLAW_WINDOWS_TASK_NAME=OpenClaw Gateway"
set "OPENCLAW_SERVICE_MARKER=openclaw"
set "OPENCLAW_SERVICE_KIND=gateway"
rem launch wb-shim (Claude Code relay) if not running
wscript.exe "C:\Users\Elysia\.claude\wb-shim\shim-launcher.vbs"
"C:\Program Files\nodejs\node.exe" --max-old-space-size=8054 C:\Users\Elysia\AppData\Roaming\npm\node_modules\openclaw\dist\index.js gateway --port 18789 --task-supervisor < NUL

