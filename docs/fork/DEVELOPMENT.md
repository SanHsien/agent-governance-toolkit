# 開發環境

維護者與 AI 接手用的開發文件。產品使用方式在 [`README.md`](../../README.md)；上游同步在 [`UPSTREAM.md`](UPSTREAM.md)；決策在 [`DECISIONS.md`](DECISIONS.md)；風險快照在 [`../../REVIEW.md`](../../REVIEW.md)。

## 架構

```text
Agent / Framework（LangChain、CrewAI、MAF、OpenAI Agents …）
        │
        ▼
 govern() / Kernel adapter     攔截 tool call、委派、API
        │
        ├── Policy engine      YAML / OPA / Cedar / ACS（policy-engine/）
        ├── Identity           SPIFFE / DID / mTLS
        └── Audit log          SHA-256 / Merkle 稽核
        │
        ├── Allowed ──► Tool 執行
        └── Denied  ──► GovernanceDenied
```

Python 產品在 `agent-governance-python/`。TypeScript、.NET、Rust、Go SDK 在對應的 `agent-governance-*` 目錄。`examples/` 是可跑的整合範例。根目錄 `tools/`、`docs/fork/`、`FORK.md` 是本 fork 的開發與治理骨架，不要當成產品裝包。

## 本機開發（Windows）

### 維護骨架（必跑）

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements-dev.txt
$env:PYTHONUTF8 = "1"
pwsh -NoProfile -File tools\dev_check.ps1
```

等價一鍵：

```powershell
pwsh -NoProfile -File tools\bootstrap_dev.ps1
```

沒有實際跑過 Windows gate，不要宣稱本機開發環境已可用。這個 gate **不安裝** `agent-governance-toolkit[full]`，因此 **不能** 證明 LangChain／CrewAI 治理路徑在這台 Windows 上已可攔截 tool call。

### 產品使用（可選，不進 fork CI）

官方套件仍從上游發佈：

```powershell
pip install "agent-governance-toolkit[full]"
```

從原始碼開發單一 Python 套件時，以上游 [`CONTRIBUTING.md`](../../CONTRIBUTING.md) 的步驟為準（需 Python 3.10+；本機 gate 用 3.14 只跑維護工具）。

```powershell
cd agent-governance-python
python -m venv .venv
.venv\Scripts\activate
pip install --no-cache-dir --no-deps -e agent-governance-toolkit-core
pip install -e "agent-os[dev]"
cd agent-os
pytest
```

不要把完整 monorepo 測試矩陣當成 fork 一鍵驗收。官方 TypeScript／.NET／Rust／Go 矩陣保留上游 repo 閘門；本 fork 的有限 Windows 產品驗收另由下列 workflow 執行。

本 fork 在 GitHub 上實際會跑的 workflow 只有 fork 自己的五支：`fork-maintenance.yml`（必要檢查
`fork gate (windows-latest)`）、`fork-product-windows.yml`、`upstream-check.yml`、
`dependency-freshness.yml`、`fork-codeql.yml`（每週程式碼掃描）。其餘 42 支上游 workflow 除了 job 層的 repository guard，自
2026-11-21 起也在 GitHub 端停用（`disabled_manually`），不會再建立 skipped run；理由與還原方式見
[`DECISIONS.md`](DECISIONS.md) 2026-11-21。

可選 dashboard（本線 overlay 只聽本機）：

```powershell
docker compose --profile dashboard up --build dashboard
```

瀏覽器開 <http://127.0.0.1:8501>。埠綁在 loopback；容器內 Streamlit 仍聽 `0.0.0.0`，那是給 Docker mapping 用。

## Canonical gate

`tools\dev_check.ps1` 會依序：

1. `python -m compileall`（`tools`）
2. `ruff check`（E9 + F，target py310）
3. `pytest -c tools/pytest.ini tools/tests`
4. `python tools/check_links.py`
5. `pytest agent-governance-python/agent-os/tests/test_mcp_auth_enforcement.py -q`

`fork-maintenance.yml` 僅在 Windows 跑同一套。推 `main` 前先跑本機 gate。

## 有限 Windows 產品驗收

`fork-product-windows.yml` 僅在本 fork 的相關產品路徑 push／PR 與手動觸發時執行。
七個獨立 job 分別驗收 Rust workspace、Copilot extension、原生 policy Node SDK、
TypeScript SDK、Mastra adapter、agent-sre 與 agent-lightning。
官方生成的 `policy-engine-ci.yml` 與發布 guard 保持原狀。

- Rust 執行 `cargo build --release --workspace --locked` 與
  `cargo test --release --workspace --locked`。
- Copilot 執行 `npm ci --ignore-scripts`、`npm run build`、`npm test -- --runInBand`。
- TypeScript SDK 執行 `npm ci --ignore-scripts`、`npm run build`、`npm test -- --runInBand`。
- VS Code 外掛的完整測試及本機 VSIX 封裝見下方[獨立步驟](#vs-code-外掛)。
- Mastra adapter 執行 `npm ci --ignore-scripts`、`npm run patch:dependencies` 與
  `node scripts/patch-provider-utils.mjs --check`，再執行 `npm run build`、
  `npm run lint` 與 `npm test`。安裝 hook 被關閉時，backport 不會自動套用；
  explicit patch／verify 不可省略。完整契約見 Mastra adapter 的 README。
  兩者使用 Node 22，job cap 為 20 分鐘；維護回歸放在各自產品套件，
  不讓 fork gate 要求已安裝產品依賴。驗收後以 git diff 拒絕 manifest／lock 變動。
- agent-sre 與 agent-lightning 各跑整套 `python -m pytest tests`（Python 3.13，job cap 20 分鐘），
  不使用 `--deselect` 或 marker 過濾；新的失敗不得靠排除測試來變綠。
  agent-sre 的 `pip install -e ".[dev]"` 會解析 `agent-governance-toolkit-core`，其釘住的
  `agent-control-specification` 預發行版不在 PyPI（上游要另外建原生 SDK），pip 會退回已發佈的 4.x
  wheel。因此 job 以內嵌 Python（`tomllib`）讀 `pyproject.toml` 的 `dev` extra 安裝，
  另補 `httpx`、`cryptography`（否則 API server 與 SBOM 簽章測試會 skip），並以
  `PYTHONPATH=src` 直接匯入原始碼。agent-lightning 無執行期相依，直接 `pip install -e ".[dev]"`；
  其 `test_backward_compat_shim` 需要 `agent_os`（optional extra），會以 `importorskip` 跳過。
- Node SDK 執行 `npm ci --ignore-scripts`、checksum 固定的 Windows OPA 下載與
  `npm run test:ci`。專用 `build:test:ci`／`test:ci` 保留既有 `npm test` 的建置與測試操作，
  另透過 napi 的 `--cargo-flags="--locked"` 傳至 Cargo，僅建置一次。
  既有 `build`／`build:test`／`test` 不變。
  TAP 中兩項 bundled OPA 測試必須實際通過，skip 會讓 job 失敗。

Rust／Node job overall cap 為 60 分鐘，build／test step 有各自具名上限。
本機若沒有 MSVC，不重跑原生建置；本機 fork gate 不能取代上述 hosted 結果。
原生產品驗收必須取得該提交的 hosted Windows 實證；本機 fork gate 不能作為替代。

## VS Code 外掛

使用 Git、Python 3.10 以上、Node.js 22 以上、npm 及 VS Code 1.85 以上。從 repo 根目錄開始。

```powershell
Push-Location agent-governance-typescript\agent-os-vscode
try {
    npm install --ignore-scripts --package-lock=false
    if ($LASTEXITCODE) { throw "npm install failed" }
    npm test
    if ($LASTEXITCODE) { throw "VS Code test failed" }
} finally {
    Pop-Location
}
node --test tools/test_vscode_activation.cjs
if ($LASTEXITCODE) { throw "Activation regression" }
python tools\package_vscode.py --out "$env:TEMP\agent-os-vscode-local-5.0.0.vsix"
```

- `npm test` 檢查外掛和 React 面板的型別、建置資源、執行 ESLint，再開啟空白的 VS Code。需要時從官方下載。已有可信的 `Code.exe` 可先把完整路徑填入 `$env:VSCODE_TEST_EXECUTABLE_PATH`。測試採用獨立的使用者資料及外掛目錄，保留沙盒和工作區信任，關閉測試設定檔的 AI 功能並隔離 Python 後端。只有實際執行測試且無失敗才會產生完成紀錄。這項桌面測試在本機執行。
- 封裝也可在外掛目錄執行 `npm run package -- --out "$env:TEMP\agent-os-vscode-local-5.0.0.vsix"`。兩種入口共用同一支工具，擇一即可。它依 Git 追蹤清單從工作樹複製輸入，在暫存區安裝依賴和編譯。只在暫存資訊清單使用 `sanhsien-local.agent-os-vscode`。原始套件保留 `@microsoft/agent-os-vscode`。請勿直接對原始名稱執行 `vsce package`。
- 驗證成功會印出 `Verified`。若有缺檔，確認新增的導覽、資源或原始碼已納入 Git 追蹤。若安裝中斷，依 npm 錯誤檢查來源與版本。重試請指定 repo 外尚未使用的檔名。它不覆寫既有 VSIX。
- 如需測試成品，可用 `code --user-data-dir "$env:TEMP\agt-test-data" --extensions-dir "$env:TEMP\agt-test-ext" --new-window` 開啟測試視窗。請用未使用過的目錄。只在該視窗從 VSIX 安裝，核對本機識別碼。確認 `Agent OS: Show Audit Log` 開啟 Audit Log 分頁，側欄可用 Ctrl+Shift+上下鍵移動焦點。結束後在該視窗解除安裝。封裝和這項測試均不會替使用者啟用雲端帳號或驗收線上後端。

## 不要做的事

- 不要把 `README.md` 改寫成維護索引。
- 不要在本 fork 發 PyPI、npm、NuGet 或 GHCR。
- 不要部署 GitHub Pages 文件站。
- 不要拿真實 Azure 租戶、生產稽核日誌或未公開政策包當 fixture。
- 不要啟用 Dependabot 自動合併。
- 不要把 dashboard／OpenClaw demo 埠改回對 `0.0.0.0` 發佈，除非維護者明確要對區網開放。
