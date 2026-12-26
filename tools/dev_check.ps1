[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repoRoot

$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"
if (Test-Path -LiteralPath $venvPython) {
    $pythonExe = $venvPython
} else {
    $pythonExe = (Get-Command python -ErrorAction Stop).Source
}

$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

function Invoke-PythonStep {
    param(
        [Parameter(Mandatory)]
        [string]$Label,
        [Parameter(Mandatory)]
        [string[]]$Arguments
    )

    Write-Host "==> $Label"
    & $script:pythonExe @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Label failed with exit code $LASTEXITCODE"
    }
}

Invoke-PythonStep -Label "Compile fork Python" -Arguments @(
    "-m", "compileall", "-q", "tools"
)
Invoke-PythonStep -Label "Ruff (E9 + F)" -Arguments @(
    "-m", "ruff", "check", "--select", "E9,F", "--target-version", "py310",
    "tools"
)
Invoke-PythonStep -Label "Pytest (fork tools)" -Arguments @(
    "-m", "pytest", "-c", "tools/pytest.ini", "tools/tests"
)
Invoke-PythonStep -Label "Check fork Markdown links" -Arguments @(
    "tools\check_links.py"
)

# 上游那 22 個 job 的 CI 全部鎖在 microsoft/ 名下（見 FORK.md），所以本 fork 改過的
# 產品碼在 ci.yml 裡是不會被測到的。凡是本線與上游分歧的產品檔，對應的測試要列在
# 這裡——否則它就只有本機跑過一次，之後沒有任何東西看著它。
# 2026-10-06 全樹同步上游後，產品碼已與上游一致（#4157/#3853/#3913 等都已由上游版本取代）；
# 這支測試保留為本 fork 唯一在本機實跑的產品測試。日後新增分歧就往下加。
Invoke-PythonStep -Label "Pytest (fork-divergent product code)" -Arguments @(
    "-m", "pytest",
    "agent-governance-python/agent-os/tests/test_mcp_auth_enforcement.py",
    "-q"
)

# 2026-11-23：mcp-kernel-server 的工具改成會寫 audit log（上游的 log_entry 沒有呼叫端，
# get_audit_log 永遠回空）。這是分歧產品碼，整個模組的測試放這裡；只用標準函式庫，
# 另需 pytest-asyncio（requirements-dev.txt）。
Invoke-PythonStep -Label "Pytest (fork-divergent mcp-kernel-server)" -Arguments @(
    "-m", "pytest",
    "agent-governance-python/agent-os/modules/mcp-kernel-server/tests",
    "-q", "-p", "no:cacheprovider"
)

# 2026-12-26：iatp 的飛行紀錄器不再讓外部傳入的追蹤編號決定檔案路徑（分歧產品碼，上游未修）。
Invoke-PythonStep -Label "Pytest (fork-divergent iatp telemetry)" -Arguments @(
    "-m", "pytest",
    "agent-governance-python/agent-os/modules/iatp/iatp/tests/test_telemetry.py",
    "-o", "pythonpath=. ../../../agent-primitives",
    "-q", "-p", "no:cacheprovider"
)

Write-Host "WINDOWS DEV CHECK GREEN"
