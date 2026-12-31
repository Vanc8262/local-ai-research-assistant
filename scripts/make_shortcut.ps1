# Make the "Local chat" shortcut on the desktop and in the Start menu. Run it after the venv is set up and
# the page is built; running it again replaces both, such as after moving the project folder.
#
#   powershell -ExecutionPolicy Bypass -File scripts\make_shortcut.ps1
$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repo ".venv\Scripts\python.exe"
$page = Join-Path $repo "chat_ui\dist\index.html"
$icon = Join-Path $repo "scripts\local-chat.ico"
if (-not (Test-Path -LiteralPath $python)) {
    throw "$python is missing. In the project folder, run: py -3 -m venv .venv, then .\.venv\Scripts\python.exe -m pip install -e "".[app]"""
}
if (-not (Test-Path -LiteralPath $page)) {
    throw "The page is not built yet. In the project folder, run: powershell -ExecutionPolicy Bypass -File scripts\build_chat_ui.ps1"
}

$shell = New-Object -ComObject WScript.Shell
# GetFolderPath follows a desktop that OneDrive has moved.
foreach ($folder in [Environment]::GetFolderPath("Desktop"), [Environment]::GetFolderPath("Programs")) {
    $path = Join-Path $folder "Local chat.lnk"
    $link = $shell.CreateShortcut($path)
    # These take a path with spaces as it is; quote marks would become part of the path.
    $link.TargetPath = $python
    $link.Arguments = "-m assistant app --from-shortcut"
    $link.WorkingDirectory = $repo
    $link.WindowStyle = 7       # minimised
    $link.IconLocation = "$icon,0"
    $link.Description = "Chat with the models on this PC"
    $link.Save()
    Write-Host "Made $path"
}
