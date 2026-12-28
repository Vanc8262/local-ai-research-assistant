# Start llama-swap on 127.0.0.1:1234 with services/llama-swap/config.yaml, or the file given by -Config.
# Needs, once: scripts\install_llama_cpp.ps1 (llama-server), scripts\copy_models.ps1 (the
# GGUF files in D:\models) and `winget install mostlygeek.llama-swap`. assistant.toml has
# model_server = "llama-swap" to match.
#
#   powershell -ExecutionPolicy Bypass -File scripts\start_llama_swap.ps1
param(
    [string]$Listen = "127.0.0.1:1234",
    [string]$Models = "D:\models",
    [string]$LlamaCpp = (Join-Path $env:USERPROFILE "tools\llama.cpp"),
    [string]$Config = ""
)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent

function Find-One([string]$Root, [string]$Pattern, [string]$What) {
    $hit = Get-ChildItem -Path $Root -Recurse -File -Filter $Pattern -ErrorAction SilentlyContinue |
        # MTP-ONLY files are draft heads (D:\models\qwen3.5-9b-mtp), not a model that runs on its own
        Where-Object { $_.Name -notlike "mmproj*" -and $_.Name -notlike "*MTP-ONLY*" } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $hit) { throw "Could not find $What ($Pattern under $Root). Run scripts\copy_models.ps1, or download it into $Root." }
    return $hit.FullName
}

# llama-server from install_llama_cpp.ps1; its CUDA DLLs sit beside it.
$current = Join-Path $LlamaCpp "current.txt"
if (-not (Test-Path $current)) { throw "No llama.cpp install found. Run scripts\install_llama_cpp.ps1 first." }
$bin = (Get-Content $current -Raw).Trim()
$env:LLAMA_SERVER = Join-Path $bin "llama-server.exe"
if (-not (Test-Path $env:LLAMA_SERVER)) { throw "$env:LLAMA_SERVER is missing. Rerun scripts\install_llama_cpp.ps1." }
$env:PATH = "$bin;$env:PATH"

$env:GEMMA_GGUF = Find-One $Models "*gemma-4-E4B*q4_0*.gguf" "Gemma 4 E4B QAT"
$env:QWEN_GGUF = Find-One $Models "*Qwen3.5-9B*Q4_K_M*.gguf" "Qwen3.5 9B Q4_K_M"
# Qwen3.5 9B's MTP draft (D:\models\qwen3.5-9b-mtp, from a4lg/Qwen3.5-9B-MTP-ONLY-GGUF): speeds up
# decoding about 1.66x. If the file is missing, QWEN_DRAFT_ARGS gets a harmless repeat of -np 1 (not "",
# which deletes the variable in PowerShell) and Qwen runs without speculative decoding.
if (-not $env:QWEN_DRAFT_ARGS) {
    $qwenDraft = Get-ChildItem -Path $Models -Recurse -File -Filter "*Qwen3.5-9B-MTP-ONLY*Q4_K_M*.gguf" -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($qwenDraft) {
        # No quotes around the path: llama-swap passes them through, and llama-server then looks for a
        # file named '"D:\...gguf"' (2026-12-06). So the draft's path must not contain spaces.
        $env:QWEN_DRAFT_ARGS = "--model-draft $($qwenDraft.FullName) --spec-type draft-mtp --spec-draft-n-max 2"
    } else {
        $env:QWEN_DRAFT_ARGS = "-np 1"
    }
}
$env:NOMIC_GGUF = Find-One $Models "*nomic-embed-text-v1.5*.gguf" "nomic-embed-text v1.5"

# The chat referee (REFEREE_GGUF, model "referee") is optional: set REFEREE_GGUF to its file before starting
# (it is passed through to llama-swap as is). The pinned bench v1 referee is MiniCheck (MINICHECK_GGUF, below).
# llama-swap fills in ${env.X} across the whole config and refuses to load it when any X is unset,
# so without a referee the variable still needs a value: a path that does not exist. Only a request
# for the referee then fails (llama-server cannot open it); the other models load as usual. It must
# not be "": assigning an empty string deletes the variable in PowerShell.
if (-not $env:REFEREE_GGUF) {
    $env:REFEREE_GGUF = Join-Path $Models "no-referee-set.gguf"
    Write-Host "Chat referee: not set (REFEREE_GGUF points at the placeholder $env:REFEREE_GGUF)"
} else {
    if (-not (Test-Path $env:REFEREE_GGUF)) { throw "REFEREE_GGUF does not exist: $env:REFEREE_GGUF" }
    Write-Host "Chat referee: $env:REFEREE_GGUF"
}

# Qwen4-35B-A3B (optional, fit probe): its own llama.cpp build in tools\llama.cpp-qwen4 (install with
# install_llama_cpp.ps1 -Dest "$env:USERPROFILE\tools\llama.cpp-qwen4") and its GGUF under D:\models.
# Like the referee, missing files get placeholder paths so the other models still load; only a request
# for qwen4-35b-a3b then fails. QWEN4_ARGS carries the configuration under test (default: all experts
# on the CPU, the safest start).
if (-not $env:LLAMA_SERVER_QWEN4) {
    $qwen4Current = Join-Path (Split-Path $LlamaCpp -Parent) "llama.cpp-qwen4\current.txt"
    if (Test-Path $qwen4Current) {
        $env:LLAMA_SERVER_QWEN4 = Join-Path (Get-Content $qwen4Current -Raw).Trim() "llama-server.exe"
    } else {
        $env:LLAMA_SERVER_QWEN4 = Join-Path $Models "no-qwen4-build\llama-server.exe"
    }
}
if (-not $env:QWEN4_GGUF) {
    $qwen4Hit = Get-ChildItem -Path $Models -Recurse -File -Filter "*Qwen4-35B-A3B*.gguf" -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -notlike "mmproj*" -and ($_.Name -notmatch "-of-\d+" -or $_.Name -match "-00001-of-") } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($qwen4Hit) {
        $env:QWEN4_GGUF = $qwen4Hit.FullName
    } else {
        $env:QWEN4_GGUF = Join-Path $Models "no-qwen4.gguf"
    }
}
if (-not $env:QWEN4_ARGS) {
    $env:QWEN4_ARGS = "-cmoe"
}
Write-Host "Qwen4: $env:QWEN4_GGUF ($env:QWEN4_ARGS) via $env:LLAMA_SERVER_QWEN4"
# MINICHECK_GGUF is the pinned bench v1 referee (evals\bench_v1.toml checks its sha256); GUARDIAN_GGUF was a
# calibration candidate. Both are optional in the same way.
if (-not $env:MINICHECK_GGUF) {
    $env:MINICHECK_GGUF = Join-Path $Models "no-minicheck-set.gguf"
} elseif (-not (Test-Path $env:MINICHECK_GGUF)) { throw "MINICHECK_GGUF does not exist: $env:MINICHECK_GGUF" }
if (-not $env:GUARDIAN_GGUF) {
    $env:GUARDIAN_GGUF = Join-Path $Models "no-guardian-set.gguf"
} elseif (-not (Test-Path $env:GUARDIAN_GGUF)) { throw "GUARDIAN_GGUF does not exist: $env:GUARDIAN_GGUF" }

$swap = (Get-Command llama-swap -ErrorAction SilentlyContinue).Source
if (-not $swap) {
    $swap = Get-ChildItem -Path (Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages") -Recurse -File `
        -Filter "llama-swap.exe" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $swap) { throw "llama-swap not found. Install it with: winget install mostlygeek.llama-swap" }

# What llama-swap starts with, for the bench's pin check: the eval runs in another shell.
# A failed write only weakens that check, so llama-swap still starts; an old file must not stay behind.
$draftFile = Join-Path $repo "services\llama-swap\qwen_draft_args.json"
try {
    [IO.File]::WriteAllText($draftFile,
        (ConvertTo-Json @{ QWEN_DRAFT_ARGS = [string]$env:QWEN_DRAFT_ARGS }),
        (New-Object System.Text.UTF8Encoding($false)))
} catch {
    Write-Warning "Could not write $draftFile ($($_.Exception.Message))"
    Remove-Item $draftFile -Force -ErrorAction SilentlyContinue
}

Write-Host "llama-server: $env:LLAMA_SERVER"
Write-Host "Gemma: $env:GEMMA_GGUF`nQwen:  $env:QWEN_GGUF ($env:QWEN_DRAFT_ARGS)`nNomic: $env:NOMIC_GGUF"
Write-Host "llama-swap on http://$Listen (Ctrl+C to stop)"
if (-not $Config) { $Config = Join-Path $repo "services\llama-swap\config.yaml" }
& $swap --config $Config --listen $Listen
