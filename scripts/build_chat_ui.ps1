# Build the chat page (chat_ui) that `python -m assistant app` serves. Run it once, and again after a
# change to chat_ui. Needs Node 22.22.2 or newer in version 22, or 24.15 or newer.
#
#   powershell -ExecutionPolicy Bypass -File scripts\build_chat_ui.ps1
$ErrorActionPreference = "Stop"

$needed = "Node 22.22.2 or newer (or 24.15 or newer) is needed: winget install OpenJS.NodeJS.LTS"
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw $needed }
$found = & node --version
if ($LASTEXITCODE -ne 0) { throw "node --version failed (exit $LASTEXITCODE)" }
$version = [version]($found.TrimStart("v") -replace "-.*$", "")
$ok = ($version.Major -eq 22 -and $version -ge [version]"22.22.2") -or ($version -ge [version]"24.15.0")
if (-not $ok) { throw "$needed. This is $found." }

Push-Location (Join-Path $PSScriptRoot "..\chat_ui")
try {
    # npm.cmd, because Windows can be set to refuse npm's own .ps1. Install scripts stay off.
    & npm.cmd ci --ignore-scripts
    if ($LASTEXITCODE -ne 0) { throw "npm ci failed (exit $LASTEXITCODE)" }
    & npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw "npm run build failed (exit $LASTEXITCODE)" }
}
finally {
    Pop-Location
}
Write-Host "Built. Start the chat with: python -m assistant app"
