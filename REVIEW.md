# Repository review（Windows-first）

- Review date: 2026-09-12
- Review baseline: `0533ceaf`
- Remediation: 同日 fork-local overlay（不回貢）
- Upstream reviewed through: `0533ceaf6c5b0975bfc71bff42f6ccd2d34c8adf`
- Primary environment: Windows 11、PowerShell、Python 3.14.7（本機 gate）；產品執行建議 `pip install "agent-governance-toolkit[full]"`
- Status: 維護骨架可跑。R-01～R-04、R-06 已在本線修。R-05（產品 Python 3.10+ vs gate 3.14）與 R-07（英文 README）接受。2026-09-12 完成上游 41 commits 合併與 #3913、#3916、#3924、#3853 採用。

## 結論

這個 fork 適合作為 Windows 本機、給 Agent 維護的 AGT 開發線。產品行為跟隨 `microsoft/agent-governance-toolkit` `46463ef`。本線 overlay：繁中維護入口、Windows gate、上游追蹤、把發佈／巨型 CI／自動合併關在官方 repo，以及根目錄 dashboard／OpenClaw demo 埠綁 `127.0.0.1`。

不把 fork 當成第二個官方產品 repo。PyPI `agent-governance-toolkit`、npm `@microsoft/agent-governance-sdk`、NuGet `Microsoft.AgentGovernance`、文件站 microsoft.github.io 仍屬上游。本線 Windows gate **不安裝** 產品 extra，因此 **不能** 證明 LangChain／CrewAI tool call 已在這台機器上被攔截。

## 本輪實證

### overlay 起點（`46463ef`）

```text
git rev-parse HEAD
→ 46463ef8689433817fcc0c582a7881f515d4df15
```

實查（不是只讀 README）：

- 上游 workflow 在 overlay 後都帶 `github.repository == 'microsoft/agent-governance-toolkit'`（契約測試會鎖住）。
- 上游已刪除 `auto-merge-dependabot.yml`（2026-10-06 同步後本 fork 也沒有）；契約測試鎖住它不存在。
- `docs.yml` 部署 GitHub Pages，已閘。
- `publish.yml` / `publish-containers.yml` 已閘。
- 根目錄 `NOTICE` 是上游第三方清單；本 fork 說明在 `NOTICE.md`。
- 根目錄 `docker-compose.yml` dashboard 當時對所有介面發佈 `8501`；本線改綁 `127.0.0.1:8501`。OpenClaw demo sidecar 同樣改綁 `127.0.0.1:8081`。

### 本機 gate

```text
pwsh -NoProfile -File tools\dev_check.ps1
→ 31 passed、WINDOWS DEV CHECK GREEN
```

**沒有**用 Docker 啟動 dashboard，**沒有**對 LangChain／CrewAI 跑真實 LLM。

## 2026-10-29：deepmerge 重查回註

在 `ef6ee043688861922d852bc972b18ef852b1c5e2` 工作樹重查：Dependabot #292／#286 仍為 open、low、development，`first_patched_version` 都是 null；npm 最新仍為 4.3.1。兩套件安裝鎖定依賴後，`npm ls deepmerge` 均只經 Jest 引入，`--omit=dev` 均無匹配依賴。繼續延後、不 dismiss，不改產品或 lock；完整指令與裁決見 [維護決策](docs/fork/DECISIONS.md#2026-10-29deepmerge-延後項目重查)。本段僅回註此次依賴查核，不更新上方歷史全庫審查基準。

## 2027-01-02 Windows 外掛驗收與本機 VSIX

- `ff889423fe` 解決下方 2026-12-31 的封裝限制與 48 則 ESLint 警告。保留原始 npm 名稱，暫存建置另用 `sanhsien-local.agent-os-vscode`。補齊四份導覽，移除兩個未使用的週期更新，啟用紀錄改讀實際套件版號。重建與復原見[開發指引](docs/fork/DEVELOPMENT.md#vs-code-外掛)。
- 同一提交修復三個指令。原先在隔離環境確認上下切換指令未註冊，開啟稽核紀錄又呼叫已移除的樹狀檢視。改接側欄及 Audit Log 分頁，修正方向鍵選到錯誤容器的問題。手動切換在首尾停下，掃描輪播仍循環。
- Windows 上以 VS Code 1.151.1 執行 `npm test`，兩組 TypeScript 檢查、ESLint 零警告，40 個測試檔共 519 項通過。修正測試寫入唯讀屬性、依賴固定埠及誤判範例字串的問題，仍驗證埠占用、D3 本機內容和資源標籤。啟用時的計時器回歸測試 1 項通過。
- 本機維護檢查 72、41、150、20 項通過。封裝測試涵蓋缺檔、識別碼不同、中斷重試及保護既有輸出。實際重跑相同輸出路徑會拒絕覆寫，SHA-256 不變。解包 VSIX 5.0.0 後，在獨立的 VS Code 桌面啟用，確認四份導覽、九份面板程式、35 個宣告的指令可列出，執行三個修正的指令並驗證 Audit Log 分頁。未在日常環境安裝、未發行，未驗證外部 AI 或 Python 線上後端。
- 觀測限制包含 VS Code 內建 Copilot 探索失敗、npm 開發依賴棄用提示、`vsce` 的檔案數建議及 Python 既有棄用提示。以上與外掛的 ESLint 結果分列。未關閉檢查或變更系統保留埠。

## 2027-01-01 七個 npm 套件的 YAML 與 glob 修補

- `9e2773399a` 修正 #411 至 #419 對應的七份鎖檔。五個 CLI、MCP proxy 和 Copilot 擴充套件解析到 `js-yaml` 4.3.3。Copilot 的 Jest 使用 `glob` 15.0.14 和 `minimatch` 11.0.26，覆蓋率工具保留可當函式呼叫的舊版介面。
- Windows 全新安裝、建置和各套件測試通過。OpenCode 172 項、Copilot CLI 29 項、Codex CLI 32 項、Claude Code 54 項、Antigravity CLI 35 項、MCP proxy 11 項、Copilot 擴充套件 17 項，共 350 項通過。Claude Code 另有一項 Bash 測試依平台略過。
- 七份鎖檔的 `npm audit` 均為零筆。Copilot 在 npm 11 通過 lint 和 Jest 覆蓋率測試。npm 10.9.9 以空目錄執行 `ci --dry-run --offline` 通過，實際安裝兩次逾時，未列為通過。Windows 維護檢查四組共 278 項通過。

## 2026-12-31 TypeScript SDK 與 VS Code 外掛

以下是當日基準，外掛封裝、桌面驗收與 lint 已於 2027-01-02 在 `ff889423fe` 處理。

- `813e4f0d16` 將 Jest 與 rimraf 使用的 `glob` 更新至 15.0.14、`minimatch` 更新至 11.0.26，維持 `@isaacs/nonrecursive-glob-match` 1.1.13 和 `test-exclude` 需要的 3.1.5 例外。升級兩條 `semver` 相依，限 nyc 的 YAML 解析器升至 4.3.3。先把實際安裝版本的斷言改為修補版，舊版重現失敗，更新後四項 YAML 測試通過。
- SDK 全新安裝、建置、lint、型別檢查與 43 組 712 項 Jest 測試通過。使用 `--detectOpenHandles` 檢查結束狀態，沒有強制關閉測試程序。Windows 維護檢查使用依 `requirements-dev.txt` 建立的獨立環境。
- `379e4d984b` 修正外掛指定不存在的 TypeScript 5.3.0、缺少 `fetch` 型別及四份範本註解內的反引號。後者會提早結束字串，導致語法錯誤或把字串當作函式。外掛開發工具使用 Node.js 22 以上，未變更 VS Code 的版本要求。SDK 鎖檔及外掛在暫存目錄解析的依賴各經 `npm audit` 查核，當次皆為零筆。外掛未追蹤鎖檔，未來解析可能不同。
- 外掛編譯與靜態檢查通過，lint 有 48 則警告。以空白 VS Code 模組替身在本機載入生成的 JavaScript，四個範本測試和十一個跳脫測試通過。另以外掛使用的檔案搜尋方式找到 40 個測試檔，未啟動 VS Code 或執行完整桌面測試。
- `vsce ls` 拒絕上游 npm 名稱 `@microsoft/agent-os-vscode`。該識別碼亦列於 `scripts/check_dependency_confusion.py`，本次保留不變。未產生或發布 VSIX。

## 已修 findings

| ID | 內容 | 處理 |
| --- | --- | --- |
| R-01 | fork clone 預設 `gh` 打向上游 | `FORK.md`、`AGENTS.md` overlay、`.cursor/rules/no-upstream-pr.mdc` |
| R-02 | 發佈／Pages／自動合併會在 fork 上跑 | 上游 workflow 官方-repo guard |
| R-03 | 無 Windows 一鍵 gate | `tools/dev_check.ps1`、`tools/bootstrap_dev.ps1` |
| R-04 | 無上游水位 | `tools/upstream_baseline.json`、`docs/fork/UPSTREAM.md` |
| R-06 | `docker-compose.yml` dashboard 聽 `0.0.0.0` | 埠改綁 `127.0.0.1:8501`；OpenClaw demo 一併改 `127.0.0.1:8081`。容器內仍聽 `0.0.0.0`，給 Docker mapping 用 |

## 接受、不改契約

| ID | 內容 | 理由 |
| --- | --- | --- |
| R-05 | 產品 Python 是 3.10+；Windows gate 用 3.14 | gate 只跑維護工具。不把產品下限改成 3.14 |
| R-07 | 雙語入口 | 根目錄 `README.md` 為繁中，英文在 `README.en.md`。2027-01-02 於 `ff889423fe` 同步說明本機封裝。 |

## 尚未宣稱範圍

- 未在本機對 LangChain／CrewAI 跑真實 LLM tool call。
- 未跑上游完整 `ci.yml`（已閘在官方 repo）。
- 未發佈任何套件或容器。
- 未把 overlay 送回上游。
