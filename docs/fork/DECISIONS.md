---
title: 維護決策
last_reviewed: 2026-11-25
owner: agt-maintainers
---

# 維護決策

## 2026-08-28：建立 Windows-first 維護型 fork

**決定**：fork `microsoft/agent-governance-toolkit`，保留 MIT 與完整歷史。本線與上游預設分支都是 `main`。本線聚焦 Windows 開發 gate、fork CI、workflow 官方-repo 閘門，以及逐筆審查的上游追蹤。根目錄 `README.md` 保持上游英文，繁中維護入口在 `FORK.md`。

**理由**：AGT 已是可用的 Agent 安全核心（政策引擎、Token 預算熔斷、LangChain／CrewAI adapter、OWASP Agentic Top 10）。缺的是 Windows 11 上可重現的開發／驗收骨架，以及不誤發官方套件的 fork 邊界。直接用上游 repo 難以長期記錄 fork 取捨。英文 README 是產品文件與版本橫幅契約（見上游 `AGENTS.md`），不改寫成繁中落地頁。

**限制**：

- 不把 fork 包裝成原創專案，不移除 Microsoft 作者、商標說明與官方連結。
- 不發佈 PyPI、npm、NuGet、GHCR 或 GitHub Pages 文件站。
- 維護 gate 不安裝產品依賴（LangChain、CrewAI、完整 `[full]` extra）。
- 上游更新必須逐筆審查。
- 不自動合併 Dependabot。

## 2026-08-28：上游 workflow 全部加上游 repo 閘門

**決定**：除本線新增的 `fork-maintenance.yml`、`upstream-check.yml`、`dependency-freshness.yml` 外，既有 GitHub Actions 都加上 `github.repository == 'microsoft/agent-governance-toolkit'`。包含 `ci.yml`、`publish.yml`、`publish-containers.yml`、`docs.yml`、`auto-merge-dependabot.yml`，以及 AI 掃描、welcome、stale、CodeQL、ClusterFuzzLite 等。

**理由**：上游 `ci.yml` 是跨語言巨型矩陣且有每日 cron；`docs.yml` 會部署 GitHub Pages；`publish.yml` 會發登錄庫；`auto-merge-dependabot.yml` 違反本線「讀 diff 才合併」；`pull_request_target` 類 workflow 在 fork 上風險更高。閘門讓那些工作在本 fork 直接跳過。同步上游時若衝突，保留閘門。

## 2026-08-28：依賴新鮮度只看維護工具

**決定**：`tools/check_dependency_freshness.py` 只讀 `requirements-dev.txt`。產品 pin 在各套件 `pyproject.toml`，交給 Dependabot。

**理由**：上游有數十個 Python／npm／NuGet／crate pin。每月拿它們對 PyPI 會永遠紅燈。Dependabot 已能對產品依賴開 PR；維護工具的地板檢查保持可讀。

## 2026-08-28：不啟用 Dependabot 自動合併

**決定**：Dependabot 只開 PR；CI 與人工讀 diff 通過後才合併。上游 `auto-merge-dependabot.yml` 已閘在官方 repo。

**理由**：產品依賴會改治理語意與發佈面，不適合自動合併。本線品質關卡禁止 loop／gate 自動合併。

## 2026-08-28：不改產品 docker-compose 或 SDK 預設

**決定**：本輪不硬化 `docker-compose.yml`、不改 `govern()` 預設政策、不改各語言 SDK。

**理由**：Compose 是上游開發容器（dashboard 走 profile）。產品預設屬上游契約；本輪只加維護骨架。殘餘風險寫進 `REVIEW.md`。

**狀態**：已被下一則推翻（dashboard／OpenClaw 埠改綁 loopback；SDK 預設仍不改）。

## 2026-08-28：審查可修項改在本線 overlay，不回貢

**決定**：推翻上一則「不改 Compose」的限制。本線把根目錄 dashboard 埠改成 `127.0.0.1:8501`，把 OpenClaw demo sidecar 改成 `127.0.0.1:8081`。容器內 `--server.address=0.0.0.0`／`HOST=0.0.0.0` 保留，否則 Docker port mapping 失效。`.gitignore` 加 `.agt/`。`SECURITY.md` 寫明 overlay 與殘餘風險。不改產品 CLI／模組的 `--host 0.0.0.0` 預設。不硬化套件樹裡其他 example Compose。不 pin 已閘門 workflow 的 Action SHA（它們本來就幾乎都 pin 了，且本 fork 不會跑）。不把產品 Python 下限改成 3.14。不回貢上游。

**理由**：維護者要求審查裡可修的都修，且先不考慮回貢。根目錄 Compose 與 OpenClaw demo 是本機一鍵啟動面，對區網暴露沒有好處。SDK 預設與套件範例 Compose 每次上游同步都會衝突，改了也證明不了產品回歸。

## 2026-08-28：日常直接推 main

**決定**：日常修改在本機跑 `tools\dev_check.ps1` 後直接推 `origin/main`。Dependabot 與外部貢獻仍走 PR，合併前讀 diff。

**理由**：對齊其他 SanHsien 維護 fork。產品測試仍在上游 `ci.yml`；本線 gate 是維護骨架。

## 2026-08-29：上游檢查補上 PR 與 issue 兩個面向

**決定**：`check_upstream_updates.py` 補上以 `--state all` 收集上游 PR／issue 的邏輯，
`upstream-check.yml` 補 `GH_TOKEN: ${{ github.token }}`，新增 `tests/test_upstream_updates.py`。
Baseline 既有的水位不動。

**理由**：`docs/UPSTREAM.md` 早就寫著「四個面向都要看」，`upstream_baseline.json` 也記著
`reviewed_pr_through` 與 `reviewed_issue_through`——但**沒有任何程式讀那兩個欄位**，檢查器只比對
commit 水位。那兩個面向不是「查過沒發現」，是根本沒查，而每週的排程報告長得跟查過一樣綠。
這是艦隊層級的問題：24 個 fork 裡 21 個都這樣（`SanHsien/repo-fleet-ops` 的 `docs/INCIDENTS.md`
第十條）。參考實作是 `SanHsien/harness-guard`。

三個性質，缺一不可：

- **`--state all`**：只查 `open` 看不到「開了又關、沒有合併」的 PR，而那正是「上游拒收、但可能對
  本 fork 有價值」的一類——已合併的遲早會經由 commit 抵達，被關掉的永遠不會。
- **`gh` 失敗時回 `None` 不回 `[]`**，報告寫 `Not checked` 並 **fail closed**（exit 2）。
  「沒查到」和「沒有」在綠色報告裡長得一樣，只有一個是真的。
- **`GH_TOKEN`**：`gh` 在 Actions 裡沒有憑證就列舉不到，配上 fail closed 會讓紅燈的意思變成
  「檢查器壞了」而不是「上游有東西」。

**證據**：落地後實跑 `python tools/check_upstream_updates.py`，三個面向都印出水位與待辦數；
本 repo 的 gate 全綠。

**已知代價**：水位以上真的有東西時，每週的 upstream-check 會回 exit 1。那是它該做的事——先前的
綠燈不是「沒有待辦」，是沒有人看。

**觸發條件**：報告列出項目時逐筆讀 diff、把採用／略過理由寫進本檔，然後才推進 baseline 的水位。


## 2026-08-30：上游四個 open PR 的逐筆判定

PR 水位 3845 → 3850。四筆都還沒被上游合併，所以不會經由 commit 軸抵達；逐筆判斷如下。

### 採用：未註冊的 MCP server 在 fallback 路徑繞過 TLS 下限（上游 PR #3849）

**在本 fork 實測重現**（`agent-governance-python/agent-os`，`PYTHONPATH=src`）：

| 呼叫 | 修正前 | 修正後 |
| --- | --- | --- |
| 已註冊的 server ＋ `http://plain/insecure` | **拒絕**（TLS 下限） | 拒絕 |
| **未註冊**的 server ＋ 同一個 `http://` URL | **放行** | 拒絕 |
| 未註冊 ＋ `https://` | 放行 | 放行 |
| 未註冊 ＋ 完全不給 URL | 放行 | 放行 |

也就是說：**allowlist 的鍵打錯一個字，傳輸層下限就等於關掉**——已註冊條目走
`entry.require_tls` 的閘門，落到 `# Fall back to default policy` 的那條路上完全沒有 TLS 檢查。
這是治理工具本身的護欄失效，不是使用體驗問題。

落地照上游：`McpAuthPolicy` 新增 `default_require_tls=True`（fail-closed）、fallback 分支補上
與已註冊條目相同的 scheme 檢查（只認 `https`／`wss`）、`from_yaml` 讀 `default_require_tls`。
**只在真的有給 URL 時才擋**，與已註冊條目的閘門一致，所以不會誤擋那些從不傳 URL 的呼叫端。

測試四條（含上游沒有的「未註冊 ＋ 不給 URL 仍放行」，釘住不誤擋這件事）：
`pytest tests/test_mcp_auth_enforcement.py` 21 passed。

### 採用：OPA timeout 測試的 30ms 太緊（上游 PR #3848）

`policy-engine/core/tests/opa.rs` 的假 opa 執行檔 `sleep 30`（秒），測試要驗的是**逾時路徑**。
30ms 的預算在忙碌的 runner 上可能在行程還沒 spawn 完就到期，那時失敗的是 spawn 而不是逾時，
測到的東西就不是這條測試要測的。改成 500ms——仍遠低於 30 秒，逾時照樣會觸發。

**本 fork 也會踩到**：`.github/workflows/ci.yml` 與 `policy-engine-ci.yml` 都跑
`cargo test --workspace`，而本 fork 的 `opa.rs:254` 就是同一行 30ms。

**驗證限制（照實說）**：本機沒有安裝 cargo（`command -v cargo` 無），所以這一行**沒有在本機
實跑過**，只有靜態核對本 fork 的那行與上游相同、且改動只動一個常數。CI 的 `cargo test` 是它的
權威環境。

### 不引用：#3846 土耳其文翻譯

新增 `docs/i18n/README.tr.md`／`quickstart.tr.md` 並改上游 README 的語言列。本 fork 沒有
`docs/i18n/` 目錄，README 也是本線自己的版本。維護一份自己讀不懂、也無法審校的翻譯，
只會變成長期漂移的死文件。

**觸發條件**：上游合併後若本 fork 決定同步整個 `docs/i18n/` 目錄，一併處理。

### 不引用：#3850 清理 workflow 裡的 flake8 指令

只改 `.github/workflows/python-app.yml`。**本 fork 沒有這支 workflow**（`ls .github/workflows/`
確認），lint 走本線自己的 CI 設定。


## 2026-08-30（補）：#3851 不引用，PR 水位 3850 → 3851

上游是 microsoft 的高速開發線，本輪處理完 `#3846`–`#3850` 之後隨即又出現 `#3851`。

**`#3851` feat: add DecisionAssure Impact – governance change impact analysis engine**：
OPEN、**100 個檔案、+8742/−434**，新增一整個「治理變更影響分析引擎」到
`agent-governance-python/agent-mesh/`。

**不引用**，兩個理由：

1. **上游還沒接受**。這是提案不是上游狀態，本 fork 的既定做法是 open PR 預設不提前引用；
   被上游合併後會經由 commit 軸抵達。
2. **本 fork 沒有現在就在痛的缺陷需要它**。這是新功能（8700 行的新引擎），不是修正。
   提前引用一個 100 檔的未採納功能，等於扛下一條上游可能不會走的分支。

**觸發條件**：上游合併它時隨 commit 軸抵達；或本線真的需要變更影響分析而上游遲遲不合併時重評。


## 2026-08-30（再補）：#3852 不引用，PR 水位 3851 → 3852

**`#3852` Loosen serde/serde_json/thiserror workspace pins**：OPEN、`+4/−4`，只動
`agent-governance-rust/Cargo.toml`，把三個依賴從精確釘版（`"=x.y.z"`）放寬成相容範圍。

**上游的理由成立，但那個理由是「發佈者」的理由**：它說對一個**發佈到 crates.io 的 library
crate** 而言，精確釘版會強迫每個下游的 `Cargo.lock` 跟著鎖死。

**本 fork 不是發佈方**：`publish.yml` 有 **9 處** `github.repository ==` guard、
`publish-containers.yml` 1 處——本 fork 的發佈流程全部被閘門擋掉，不會有任何下游消費者受這些
釘版影響。也就是說上游的痛點在這裡不存在。

**而放寬釘版對本線是負向的**：艦隊的依賴紀律是「宣告的下限是相容性承諾」，精確釘版讓本 fork
的建置可重現；放寬之後同一個 commit 在不同時間會拉到不同 patch 版，反而讓
`dependency-freshness` 的比對失去基準。

**觸發條件**：本 fork 哪天要自行發佈那些 crate（目前發佈 workflow 全被 guard 擋著）就重評；
或上游合併後隨 commit 軸抵達時，再決定要不要在本線改回精確釘版。

---

**關於這個上游的節奏**：`microsoft/agent-governance-toolkit` 是高速開發線，本輪處理
`#3846`–`#3850` 之後，`#3851`、`#3852` 在同一天內陸續出現。水位代表的是「到某個編號為止已經
逐筆看過」，不是「以後都不會再有」——之後的新項目由每週排程接手，不需要在同一輪裡追到底。

## 2026-09-12：上游 41 個提交合併、4 項關鍵 PR 採用與第二輪全量盤點

**決定**：
1. **合併 upstream/main**：將 commit 水位推進至 `0533ceaf6c5b0975bfc71bff42f6ccd2d34c8adf`（`0533cea`，`chore(deps-dev): Bump hono in /policy-engine/sdk/node (#3917)`）。合入 41 個提交，包含 Claude Code hook 啟動修復（`#3854`）、Dependabot 安全升級（`#3857`~`#3865`、`#3868`、`#3872`~`#3874`、`#3880`、`#3885`、`#3886`、`#3900`、`#3901`、`#3917`）、OpenCode 提示拒絕與秘鑰遮蔽修復（`#3674`, `#3679`）。
2. **採用 PR #3913**（`fix: opa - use --stdin-input instead of --input /dev/stdin (Windows)`）：
   - **理由**：修復 Issue #3912。Windows 沒有 `/dev/stdin`，`OPAEvaluator` CLI 模式在 Windows 執行時一律失敗並靜默回傳 `allowed=False`。改成 `--stdin-input` 移除平台相依性。本 fork 是 Windows-first，此修正屬關鍵基礎設施。
3. **採用 PR #3916**（`fix: govern - wire audit_file to FileAuditSink so file-based audit persistence actually works`）：
   - **理由**：修復 Issue #3915。`govern(audit_file=...)` 在文件上宣稱支援檔案稽核持久化，但程式碼未將參數接入 `FileAuditSink`，導致稽核日誌永遠只存在記憶體。合入其完整 HMAC 鏈式簽署、路徑正規化與檔案持久化實作。
4. **採用 PR #3924**（`fix(agent-mesh): support contains/startswith/endswith in PolicyRule condition DSL`）：
   - **理由**：條件 DSL 原先不支援字串子字串/前綴/後綴運算子，未匹配時直接 `return False`。若規則是 `deny`（例如 `action.tool startswith 'delete_'`），會被靜默放行，造成嚴重安全漏洞。此修正補齊運算子並維持 fail-closed。
5. **採用 PR #3853**（`fix(agent-os): redact secrets glued to a following suffix`）：
   - **理由**：修復 Issue #3494。當秘鑰後方緊接標註後綴（如 `_old` 或 `_rotated`）時，原有的單純 `\b` 邊界檢查無法匹配，導致真實明文秘鑰直接外洩。修正為前瞻斷言 `(?![A-Za-z0-9])`。同時在測試中加入 `ids` 參數，避開 Windows 下環境變數長度超過 32,767 字元的限制。
6. **不引用其餘 Open PR（#3853 ~ #3931 間其餘項目）**：
   - `#3856`（WebMCP 介面適配）：尚未定案之實驗性功能。
   - `#3871` / `#3931`（v5.0.1 hotfix 準備）：包含本地端開發中修改，待上游正式 release 再行評估。
   - `#3876`, `#3879`, `#3887`：內部重構與貢獻者檢查調整，本 fork 維護線不受影響。
   - `#3883`（DecisionAssure 影響分析引擎）：巨型功能提案（100+ 檔），非痛點修正，維持不提前引入政策。
   - `#3888`（Cedarling integration）：新增策略引擎整合，非現有 bug 修正。
   - `#3889`, `#3890`, `#3891`, `#3895`, `#3897`：文件/ADR/標章更新，本 fork 已有獨立文件體系。
   - 重複之 dependabot PR（如各模組的 vitest、qs、js-yaml、hono）：上游尚未完全合入，本 fork 等待上游常態依賴整併。
7. **Issue 研判（#3836 ~ #3930，共 11 項）**：
   - `#3884`：Windows CI 缺乏（本 fork 已有 Windows-first fork-maintenance 與 dev_check 覆蓋）。
   - `#3912`：OPA /dev/stdin（已由 PR #3913 解決）。
   - `#3915`：audit_file 未接入（已由 PR #3916 解決）。
   - `#3911`：BackendRegistry 與 govern 整合，已納入追蹤。
   - `#3923`：agentmesh 模組循環引用冷啟動延遲，後續追蹤。
   - `#3892`, `#3893`, `#3898`, `#3899`, `#3918`, `#3930`：RFC 與規範議題，無須程式碼操作。
8. **清理分支與 Tag/Release（落實單一最新原則）**：
   - 經使用者糾正，嚴格落實「單一最新分支、單一最新 tag、單一最新 release」。
   - 先前誤解而將上游 24 個歷史 tag 全數推至 origin，且僅以本地 git branch -r 檢查而漏掉 Dependabot 在 GitHub 上自動建立的另外 4 個分支。
   - 修正處置：將 Dependabot 4 筆安全相依性更新（PR `#3` brace-expansion、PR `#4` hono、PR `#5` @babel/core、PR `#6` js-yaml）逐一檢驗並合入 `main` 分支，隨後以 `gh api /repos/SanHsien/agent-governance-toolkit/branches` 與 `/tags` 直接查核遠端，全數刪除 4 個已合入之遠端分支與 23 個歷史舊 tags。GitHub 上僅嚴格保留單一分支 `main` 與單一最新 tag/release `v5.0.0`。
   - 規則寫入 `FORK.md` 與本檔。

## 2026-09-17：評估並合併 Dependabot PR #9~#27 與清理分支

**背景**：GitHub 針對相依性漏洞自動觸發 Dependabot 安全更新，陸續產生 PR #9~#27：
- PR #9：`rmcp` 2.0.0 in `/policy-engine`
- PR #10：`js-yaml` 3.15.2 in `/agent-governance-typescript`
- PR #11：`vitest` 4.1.11 in `mastra-agentmesh`
- PR #12：`vitest` 4.1.11 in `copilot-governance`
- PR #13：`vitest` 4.1.11 in `agent-os/extensions/mcp-server`
- PR #14：`hono` 4.13.8 in `agent-os/extensions/mcp-server`
- PR #15：`fast-uri` 3.1.8 in `agent-os/extensions/mcp-server`
- PR #16：`qs` 6.16.0 in `agent-os/extensions/mcp-server`
- PR #17：`js-yaml` 3.15.2 in `agent-os/extensions/copilot`
- PR #18：`@hono/node-server` 2.1.1 in `agent-os/extensions/mcp-server`
- PR #19：`brace-expansion` in `agent-os/extensions/copilot`
- PR #20：`js-yaml` 4.3.2 in `mcp-proxy`
- PR #21：`hono` 4.13.8 in `mcp-proxy`
- PR #22：`vitest` 4.1.11 in `mcp-proxy`
- PR #23：`rmcp` 2.1.0 in `/policy-engine`
- PR #24：`fast-uri` 3.1.8 in `mcp-proxy`
- PR #25：`@hono/node-server` 2.1.1 in `mcp-proxy`
- PR #26：`body-parser` 2.3.0 in `mcp-proxy`
- PR #27：`qs` 6.16.0 in `mcp-proxy`

**決定**：
1. **評估並合入 PR #9~#27**：
   - **PR #9 & #23 (`rmcp` 2.0.0 -> 2.1.0)**：徹底解決 `policy-engine` 兩項高風險 CVE（CVE-2026-63128 與 CVE-2026-63127），對照上游審計 PR #4018，引用符號完全相容，編譯測試全綠。
   - **PR #10, #17, #20 (`js-yaml`)**：解決 `agent-governance-typescript`、`copilot` 擴充套件與 `mcp-proxy` 內部之 `js-yaml` 多項 DoS 與 CPU 耗盡漏洞。
   - **PR #11~#13, #22 (`vitest` 4.1.11)**：解決 `mastra-agentmesh`、`copilot-governance`、`mcp-server` 與 `mcp-proxy` 之 `@vitest/mocker` 路徑走訪任意檔案讀取漏洞。
   - **PR #14~#16, #18, #21, #24~#27**：解決 `mcp-server` 與 `mcp-proxy` 之 `hono`、`fast-uri`、`qs`、`body-parser` 與 `@hono/node-server` 漏洞。
   - **PR #19**：解決 `copilot` 擴充套件內部之 `brace-expansion` 記憶體消耗 DoS 漏洞。
   - **驗證**：所有 PR 均通過 GitHub Actions 之 `fork gate (ubuntu-latest)` 與 `fork gate (windows-latest)`；本地 `tools/dev_check.ps1` 全綠。
   - **合入處置**：依序以 squash merge 合入 `main`，19 筆 PR 均正常結案為 MERGED，已修復告警數由 30 增加至 97（成功解決 67 項漏洞告警）。
2. **嚴格落實單一分支原則**：
   - 各 PR 合入後立即以 `--delete-branch` 刪除 origin 上的遠端分支。
   - 經 `git ls-remote --heads origin` 查核，遠端嚴格僅保留唯一分支 `main`。
3. **Dependabot 告警現況分析與錯誤研判**：
   - 診斷 Dependabot 更新失敗紀錄（如 Run #34697776783，針對 mastra-agentmesh 之 esbuild 更新）：因 `tsup: 8.5.1` 要求 `esbuild: ^0.27.0`，而修復版 esbuild 為 `>= 0.28.1`，npm 嘗試降級路徑失敗致使 Dependabot updater 報錯。
   - 其餘 19 個模組之 npm/uv 告警均屬上游 checked-in lockfiles 之相依性，依照本 fork 治理原則，靜待上游常態整併（如上游 PR #4006）。

## 2026-09-19：落實繁體中文為主、保留中英雙語 README 與作業系統純 Windows 支援

**決定**：
1. **語系文件收斂（僅保留繁體中文與英文，以繁體中文為主）**：
   - 根目錄 `README.md` 改為以繁體中文為主的產品說明與導覽，置頂提供語系切換器至 `README.en.md`。
   - 根目錄建立英文規格與產品文件 `README.en.md`，置頂提供語系切換器至 `README.md`。
   - 清理移除 `docs/i18n/` 下所有非繁體中文、非英文文件（刪除 `README.ja.md`、`README.ko.md`、`README.zh-CN.md`、`quickstart.ja.md`、`quickstart.ko.md`、`quickstart.zh-CN.md`），僅保留 `README.zh-TW.md`、`quickstart.zh-TW.md` 與英文 `README.md`。
   - 同步更新 `mkdocs.yml` 與相關導覽切換器，僅保留 English 與 繁體中文。
2. **作業系統純 Windows 支援**：
   - 於 `README.md`、`README.en.md`、`FORK.md`、`CLAUDE.md` 明確標示本 fork 僅支援 Windows 作業系統（Windows 11 / Windows Server），以 PowerShell 為主要開發與驗收環境。
   - `.github/workflows/fork-maintenance.yml` 移除 `ubuntu-latest` 執行環境矩陣，收斂為純 `windows-latest` 執行 `tools/dev_check.ps1`，移除非必要之跨平台冗餘。
3. **驗證與單一分支**：
   - 更新 `tools/tests/test_fork_overlay.py`，驗證中英雙語 README 架構與必要檔案存在。
   - 本地 `tools/dev_check.ps1` 驗收全綠（WINDOWS DEV CHECK GREEN）。
   - 推送至 `origin main`，遠端嚴格維持單一分支。

## 2026-09-30：第三輪上游審查（275 commit／222 PR／38 issue）

範圍：commit `0533cea`..`9f2512f`、PR `#3932`–`#4197`、issue `#3931`–`#4178`。本線與上游無共同祖先，只能 `cherry-pick -x`；本機 gate 不安裝產品依賴，產品套件測試多數無法在本機執行。

**採用**（cherry-pick，測試已在本機通過）：

- `#4157`（`6b64456` → `119656e`）：`mute_agent` scrubber 處理 dict key、tuple 子類別不再崩潰。diff 2 檔 43 行；`agent-os/tests/test_mute_agent.py` 21 passed。

**採用待辦（adoption pending）**，觸發條件＝本 fork 具備可執行對應套件測試的環境（`pip install` 各套件）後逐一重評：

- 安全／fail-closed 修正，本機無法驗證：`#4070`（email/basic auth 掃描複雜度）、`#4131`（MCP replay nonce 原子性）、`#4132`、`#4123`、`#4124`（編碼／不可見字元規避）、`#4069`／`#4130`／`#3746`（agt-policies；缺 `agent_control_specification`，cherry-pick 已試、測試無法 import）、`#4071`、`#4066`、`#4096`／`#4135`／`#4138`／`#4140`／`#4147`／`#4148`（agent-mesh 稽核一致性）、`#3953`、`#4026`、`#4029`、`#4158`／`#4105`／`#3955`／`#3934`（redactor；與已採用的 `#3853` 有相依，`8be4268` cherry-pick 於測試檔衝突）。
- `#4160`（agent-sre 指標反向）：cherry-pick 乾淨，但 `agent_sre` 無法 import，已捨棄。
- `#4192`／`#4193`／`#4194`／`#4152`、`#4161`／`#4162`、`#4107`：agent-mesh／agent-sre，本機無法驗證。
- OpenCode／Claude Code plugin：`#4129`／`#4142`／`#4167`／`#4179`／`#4175`／`#4178`（issue）；Node 套件測試不在本 gate。

**不適用／跟隨上游**：

- policy-engine ACS 重構與衍生修正（`#3939`、`#3940`、`#4004`、`#4014`–`#4059` 系列、issue `#3941`–`#3948`、`#4005`、`#4042`、`#4043`、`#4047`）：Rust／PyO3 大型重構，本線不建置該套件；跟隨上游。
- 新功能：`#4063` Codex hooks、`#4065`、`#4101`、`#4099`、`#4100`、`#4102`、`#4164`、`#4168`、`#4045`、`#4052`、Studio（`#4170`、`#4195`、`#4155`、`#4169`）、healthcare（`#4153`、`#4154`、`#4156`）：新增能力，非缺陷修正。
- Windows 相關：`#3913` 已在第二輪採用；本輪無新增 Windows 專屬項目。
- 依賴升級（約 120 commit／PR：npm、pip requirement、NuGet、cargo、GitHub Actions）：Dependabot 已於本線獨立處理，不逐筆合入。
- CI／workflow（`#3950`、`#3951`、`#3887`、`#4006`、`#4033`、`#4038`、`#4103`、`#4151`、`#4196`、`#4127`）：本線 workflow 全部鎖官方 repo。
- 文件／ADOPTERS／ADR／i18n（含西班牙文 README `#3673`）／CODEOWNERS：本線僅保留繁中與英文；其餘為上游專屬。
- TypeScript 7、rust `ed25519-dalek`／`serde-saphyr` 升級（`#4126`、`#4104`、`#4008`）：大型升版，本機無法建置驗證。
- 其餘 issue（`#3933`、`#3952`、`#3954`、`#3957`、`#4012`、`#4019`、`#4048`、`#4061`、`#4062`、`#4095`、`#4106`、`#4134`、`#4137`、`#4139`、`#4141`、`#4146`、`#4165`、`#4172`、`#4174`）：對應上述 PR 的問題描述，隨對應 PR 一併處置。

水位：commit `9f2512f3c70fc907fa7ddb41caea19aba046af84`，PR `4197`，issue `4178`。Baseline 代表已審查，不代表已合併。


## 2026-10-06：全樹採用上游 `c3e8229d`（296 commit，一次性整樹同步）

**決定**：維護者授權採用上游全部待辦工作。把上游 `main` `c3e8229dfb19c697468cfb790495d7174ef8bc45`（`c3e8229d`，`chore(deps): Bump fast-uri (#4223)`）整樹併入本 fork，baseline 由 `9f2512f` 推進到此 SHA。範圍：`0533cea`..`c3e8229d` 共 296 個 commit。2026-09-30 記為 adoption pending 的安全修正（`#4070`、`#4131`、`#4132`、`#4123`、`#4124`、agent-mesh 稽核一致性、redactor `#4158`／`#4105`／`#3955`／`#3934` 等）隨整樹一起進來，不再逐筆 cherry-pick。

**方法**：本 fork 的歷史在 2026-09-28 被 squash，與上游沒有共同祖先，所以用橋接 commit 製造可合併的祖先：

1. `git merge -s ours --allow-unrelated-histories 0533cea`（橋接 commit，樹不變；`0533cea` 是上次合併的上游點）。
2. `git merge upstream/main`，三方合併的 base 即 `0533cea`；30 個檔案衝突，逐檔解決。
3. 最終分支 `sync/upstream-c3e8229d` 只有一個新 commit，父為本 fork 當時的 `main`（`40efdf19`），樹等於上面解決後的合併結果。上游 296 個 commit 不進本 fork 的歷史，與 2026-09-28 squash 的方針一致。

**解決原則**：產品碼（agent-mesh、agent-os、policy-engine、SDK）以上游為準；fork 這邊只有「上游後來改寫過的 cherry-pick」就取上游，fork 專屬修正才疊在上游之上。overlay 檔保留 fork 版，只併入上游的事實性更新。

**衝突表（30 個）**

| 檔案 | 解決 | 理由 |
| --- | --- | --- |
| `agent-mesh/.../governance/audit_backends.py` | 上游 | fork 版是 `#3916` 的早期版本；上游改為「resume 時驗證整條鏈、略過不可解析行」，更嚴格 |
| `agent-mesh/.../governance/federation.py` | 上游 | 上游的 `OrgPolicyRule` 運算子實作涵蓋 fork 版全部運算子，另加錨定、缺值、NaN／inf、未知語法 fail-closed |
| `agent-mesh/.../governance/govern.py` | 上游 | 上游已有 `audit_secret_key`／`AGT_AUDIT_SECRET_KEY`，且加了 32 byte 下限 |
| `agent-mesh/.../governance/opa.py` | 上游 | `#3913`（`--stdin-input`）已在上游，並抽出 `_rego_file_for_cli()` |
| `agent-mesh/.../governance/policy.py` | 上游 | 同 federation；`contains`／`startswith`／`endswith`（`#3924`）上游版為超集 |
| `agent-mesh/tests/test_govern.py` | 上游 | 測上游行為；fork 版 `audit_secret_key=b"irrelevant-for-reading"` 在新 resume 驗證下不再成立 |
| `agent-mesh/tests/test_policy_rule_string_operators.py` | 上游 | 上游為超集；fork 的 `test_empty_operand_does_not_match_every_string` 測的行為已被上游改成 fail-closed 的「畸形條件」，被上游新測試取代 |
| `agent-mesh/tests/test_org_policy_rule_string_operators.py` | 上游 | 同上 |
| `agent-os/src/agent_os/credential_redactor.py` | 上游 | 上游版涵蓋 `#3853` 的全部 pattern，並修正 Google API key 結尾 `-` 與 Basic auth 掃描複雜度 |
| `agent-os/src/agent_os/mcp_auth_enforcement.py` | 上游 | `#3849` 已在上游；fork 只剩註解差異 |
| `agent-os/tests/test_credential_redactor.py` | 逐 hunk：保留 fork 的 `ids=`，其餘上游 | 見下「保留的 fork 差異」 |
| `agentmesh-integrations/copilot-governance/package.json` | fork | 保留 `overrides.esbuild ^0.28.1`，見下 |
| `agent-os/extensions/mcp-server/package.json` | 上游 | 上游版本都不低於 fork 版；`@vitest/coverage-v8` 4.1.10 是上游自己的組合 |
| `agent-governance-typescript/package.json` | 上游 | `js-yaml` 5.4.2、`@noble/*` 較新 |
| `policy-engine/integrations/mcp/Cargo.toml` | 上游 | `rmcp = "2.1.0"`（含 CVE 修正），與 `Cargo.lock` 一致 |
| `policy-engine/Cargo.lock` | 上游 | 與上游 manifest 一致 |
| `policy-engine/core/tests/opa.rs` | 接受上游刪除 | 上游已移除該 dispatcher；`with_eval_timeout` 在上游 `policy-engine` 全無，`#3848` 的修正對象已不存在 |
| `.github/workflows/auto-merge-dependabot.yml` | 接受上游刪除 | 本 fork 不自動合併（`AGENTS.md`：合併前讀每個 PR diff）；fork 版只是加了官方 repo 閘門的同一支 workflow，不是測試必需的 no-op。`tools/tests/test_fork_overlay.py` 改為鎖「它不存在」 |
| `agent-governance-{antigravity-cli,claude-code,copilot-cli,opencode}/package-lock.json`（4） | 上游 | 上游版 `js-yaml 4.3.2` 已含 fork 的修正 |
| `agent-mesh/packages/mcp-proxy/package-lock.json` | 上游 + `npm update` | 見下 |
| `agent-os/extensions/mcp-server/package-lock.json` | 上游 + `npm update` | 見下 |
| `agent-governance-typescript/package-lock.json` | 上游 + `npm update` | 見下 |
| `agent-hypervisor/uv.lock` | 上游 + `uv lock --upgrade-package cryptography` | 見下 |
| `README.md` | fork | 繁中主頁保留；併入上游事實更新（OWASP 徽章改為「7 項完整、3 項部分」，並把繁中頁「10/10 覆蓋」「13,000+ 測試」的主張同步更正） |
| `mkdocs.yml` | 上游 + 移除語系 | 語言切換器只留 English 與繁體中文（移除上游新增的 Español 與既有的 日本語／한국어／简体中文）；以位元組為準保留上游的 CRLF，避免整檔空白差異 |
| `docs/i18n/README.md` | fork | 語系表只列 English 與繁體中文 |
| `docs/i18n/README.ko.md` | 維持刪除 | fork 只留 zh-TW 與英文 |

解決類型計數：上游整檔 10、逐 hunk 或保留 fork 3、manifest／lock 取上游 12（其中 4 個再以 `npm update`／`uv lock` 補回 fork 已有的安全版本）、fork overlay 2、接受刪除 3。

**非衝突檔的後續處置**

- `docs/i18n/README.es.md`、`quickstart.es.md`：上游新增，fork 只留 zh-TW 與英文，移除。
- `agent-mesh/tests/governance/test_audit_backends.py`：自動合併後出現重複的 `TestFileAuditSinkConstructionValidation`／`TestFileAuditSinkExternalRotation`（fork 的 `#3916` 舊副本與上游新版並存），其中舊版 `test_write_after_external_replace_resyncs_to_new_file` 在新驗證下失敗。改取上游整檔（同時去掉 `email_validator` 的 MagicMock shim，完整安裝依賴後不需要）。
- 新 workflow `redteam-benchmark.yml`（無 secret、不發佈，但是 `ubuntu-latest` 的上游 CI）：加 `github.repository == 'microsoft/agent-governance-toolkit'` 閘門。`ci.yml` 新增的 `engine-api-conformance`、`terraform-examples` 兩個 job 靠 `needs: changes` 間接被閘，補上顯式閘門以與其他 job 一致。逐 job 檢查全部 workflow：除 `fork-maintenance.yml`、`upstream-check.yml`、`dependency-freshness.yml` 外都有閘門（直接或經 `needs`）。
- `README.en.md`（鏡像上游英文 README）：併入 OWASP 徽章、Codex CLI 列、k8s-agent-sandbox 範例列。
- `REVIEW.md`、`tools/tests/test_fork_overlay.py`、`tools/dev_check.ps1` 註解：隨 `auto-merge-dependabot.yml` 刪除與產品碼分歧消失而更新。

**保留的 fork 差異（疊在上游之上）**

1. `agent-os/tests/test_credential_redactor.py`：`@pytest.mark.parametrize(..., ids=["akia", "ghp", "aiza", "sk_live"])`。pytest 會把 parametrize id 放進環境變數 `PYTEST_CURRENT_TEST`；10 萬字元的 id 超過 Windows 環境變數 32,767 字元上限。證據：純上游樹跑 `test_credential_redactor.py` 是 153 passed、8 errors；合併後 157 passed。
2. `agentmesh-integrations/copilot-governance/package.json`：`overrides.esbuild ^0.28.1`，lock 為 esbuild 0.28.2（上游為 0.27.7，低於 Dependabot 告警的修正版 0.28.1）。同樣的 `mastra-agentmesh` override、`agent-os/extensions/copilot` 的 `qs 6.16.0` override、`agent-mesh/services/api` 的 `qs 6.16.0`、`examples/reasoning-attestation-governed` 的 `cryptography==50.0.1` 本來就是 fork-only 且上游沒有動，自動合併保留。
3. `package-lock.json` 補回 fork 已有的較新版本（不是手改，是 `npm update <pkg> --package-lock-only --ignore-scripts --legacy-peer-deps`，manifest 沒變）：`mcp-proxy`（body-parser 2.2.2→2.3.0、hono 4.13.7→4.13.13、ip-address 10.4.0→10.7.3、js-yaml 4.3.0→4.3.2、nanoid 3.3.17→3.3.20）、`mcp-server`（hono、nanoid）、`agent-governance-typescript`（@babel 系列、browserslist 系列）。`agent-hypervisor/uv.lock`：cryptography 48.0.1→49.0.0。補回並不完整：同一份 lock 的 anyio 原本有 4.14.2 與 4.15.1 兩個解析分支，合併後只剩 4.14.2（4.14.2 本身是上游 #4032 的 Dependabot 安全升版）；`@vitest/coverage-v8` 4.1.11→4.1.10、`policy-engine/Cargo.lock` 的 `rmcp-macros` 2.2.0→2.1.0（配對 `rmcp` 2.1.0，fork 先前的 CVE-2026-63127／63128 修正在 `rmcp` 2.1.0）亦為降版，未連網查證這三個版本有無獨立公告。判斷依據是把 `40efdf19` 版 lock 與上游 lock 逐套件比版本，列出「fork 較新」的清單；不是整份 lock 重新解析。
4. `agent-os/tests/test_mcp_auth_enforcement.py`：fork 原本加了四條未註冊 server 的測試，其中三條（TLS 下限、https 放行、可關閉 TLS 下限）上游已以 #3814 回歸測試收進；自動合併後兩份同名方法並存，fork 版會蓋掉上游版（ruff F811）。合併後審查發現，已刪除 fork 的三條重複，只保留上游沒有的「未給 URL 不受影響」；41 passed（上游 40）。
5. overlay：`docker-compose.yml`／OpenClaw compose 的 loopback 綁定、`requirements-dev.txt`、`.gitignore`、`docs/i18n/README.zh-TW.md` 語言列、`REVIEW.md`、`SECURITY.md`、`NOTICE.md`、`FORK.md`、`AGENTS.md` fork 段、`CLAUDE.md`、`docs/fork/**`、`tools/**`。

沒有任何一處產品原始碼（agent-mesh、agent-os、policy-engine、SDK）保留 fork 版；那些檔案與上游逐位元組相同。

**驗證證據**（隔離 venv 在 scratchpad，Windows 11、Python 3.14.8；每個測試檔各自一個行程；對照組是 `git worktree add --detach C:/GitHub/agt-upstream upstream/main`，以 `PYTHONPATH` 指向各自的 `src`）

- `git diff --name-only --diff-filter=U` 與 `git grep -nE '^(<<<<<<<|>>>>>>>) '` 皆為空。
- `pwsh -NoProfile -File tools\dev_check.ps1`：`WINDOWS DEV CHECK GREEN`（含 `tools/tests` 與 MCP 認證 41 passed）。
- agent-mesh（合併樹／純上游樹）：`test_govern` 58 passed 2 skipped／同；`test_policy_rule_string_operators` 18／18；`test_org_policy_rule_string_operators` 23／23；`test_federation` 58／58；`test_opa` 56／56（首輪存檔為 55 passed + 1 計時 flake，見下；2026-10-07 重跑 56 passed，存於 scratchpad `agt/results-merged/mesh_test_opa_rerun_20261007.txt`）（使用 OPA 0.70.0 Windows 版，SHA-256 與發行方公告一致）；`test_governance` 36／36；`governance/test_audit_backends` 34 passed 2 skipped／同；另 `test_policy_*`、`test_multi_agent_policy*`、`test_trust_policy`、`test_async_policy_evaluator`、`test_stdout_audit`、`test_govern_approval_coordinator` 全過，兩邊結果相同。`test_persistent_audit` 17 skipped（兩邊相同）。
- agent-os：`test_credential_redactor` 157 passed（上游樹 153 passed + 8 errors，原因見上）；`test_mcp_auth_enforcement` 41（上游 40）；`test_mute_agent` 21／21。
- `npm install --package-lock-only --ignore-scripts` 在 scratch 複本：13 個動過的 npm 套件 manifest 皆可解析，lock 一致（五個 CLI 套件只差 lock 根部一段 npm 11 不寫的 `overrides`，是上游 lock 本來就有的）。`uv lock --check`：`agent-hypervisor`、`agent-marketplace` 通過。Cargo：14 個 `Cargo.toml` 與 `Cargo.lock` 可被 TOML 解析，`policy-engine` 整個目錄與上游相同。

**未能驗證**

- 本機沒有 cargo／maturin，原生 ACS SDK（`policy-engine/sdk/python`）未建置；`agent-governance-toolkit-core` 依賴的 `agent-control-specification>=0.4.0b0` 不在 PyPI，因此用 `uv pip install --no-deps -e` 裝同層套件並手動裝 `dev` extra 的依賴。依賴 ACS 原生執行期的測試（agt-policies、agent-os 的 ACS 路徑）未跑。
- 所有 Rust 測試（含 `policy-engine`）、所有 npm 套件的 `vitest`／`tsc`／build、.NET、Go 皆未跑。
- 只跑了衝突與相關模組的測試檔，不是兩個套件的全套件；上游 CI 全部鎖在官方 repo，本 fork 沒有其他自動化會跑它們。
- `test_opa.py::TestBuiltinEvaluator::test_evaluation_timing`（`evaluation_ms < 100`）在機器忙碌時偶發失敗（133.9ms），重跑三次 2 過 1 敗，屬計時 flake，與合併無關（該檔與上游相同）。
- `@vitest/coverage-v8` 4.1.10 搭 `vitest` 4.1.11、`@typescript-eslint/eslint-plugin` 8.70.1 搭 `parser` 8.70.0（peer 要求 ^8.70.1）是上游 `mcp-server` manifest 自己的狀態；嚴格 peer 解析會 ERESOLVE，需 `--legacy-peer-deps`。`agent-governance-typescript` 同樣需要。未修，因為那是上游 manifest。
- `policy-engine/Cargo.lock` 取上游後，fork 之前的 `rmcp-macros 2.2.0` 回到 2.1.0（與 `rmcp 2.1.0` 配對）；沒有 cargo，無法重新解析。

**安全相關、需要審查者特別看的上游 hunk**

- `agent-os/src/agent_os/credential_redactor.py:178`：Basic auth 的 URL 內嵌憑證 pattern 由 fork 的 `(?<![A-Za-z0-9])[a-z][a-z0-9+.-]*://` 變成上游的 `[a-z0-9+.-]{1,64}://`（無左邊界、scheme 長度上限 64）。上游註解說這是為了避免無 `://` 的分隔符密集輸入造成重複掃描，且長 scheme 仍 fail-closed 遮蔽。命中範圍比 fork 版更寬，不會變弱；但行為與 fork 版不是逐字相同。
- `agent-mesh/src/agentmesh/governance/audit_backends.py:429`（`_read_last_hash`）：fork 版對「結尾壞行」寬容；上游版改成對整條既有鏈做簽章驗證，鏈不符時 `FileAuditSink` 建構就 `ValueError`（fail-closed），不可解析的行改在 `_iter_parsed_entries`（約 222 行）略過。更嚴格，但是行為變更：用不同 key 開同一檔會直接失敗。
- `agent-mesh/src/agentmesh/governance/audit_backends.py:33,385`：`fchmod` 僅在有此函式的平台套用。Python 3.13 起 Windows 也有 `os.fchmod`（本機 3.14.8 實測存在），所以 Windows 上會執行，但只切換唯讀旗標、不改 ACL。fork 舊版 `_append_line` 完全沒有 `fchmod`，這是上游的強化。
- `agent-mesh/src/agentmesh/governance/govern.py:86`：`audit_secret_key` 現在要求至少 32 bytes，短 key 直接 `ValueError`。
- `federation.py:1223`、`policy.py:391`：未知語法對 deny 規則 fail-closed（視為匹配）、對 allow 規則不匹配；`!=`／數值比較對缺值與非字串同樣依 action 方向 fail-closed。
- 這一輪沒有逐筆讀上游 296 個 commit 的 diff；採用依據是維護者授權整樹採用，加上上述測試與 fork-only 修正的逐項比對。

**觸發條件**：本 fork 若能建置原生 ACS SDK（需要 Rust）或有可用的 agent-os／agt-policies 完整測試環境，再把兩個套件的全套件測試補跑。

## 2026-10-09：延後 Rustls 安全修補

**決定**：延後處理 `rustls` (medium) 的 Dependabot 安全性警告。

**理由**：本機沒有 Rust toolchain，下次有 toolchain 時用 `cargo update -p rustls` 升到 0.23.45。

**觸發條件**：待具備 Rust toolchain 之後處理。重審日期：2026-11-01。

## 2026-10-10：Rustls PR45 與有限 Windows 產品驗收候選

採用 PR45 的單份 `agent-governance-rust/Cargo.lock` 候選，rustls 0.23.42 升至
0.23.45，rustls-webpki 0.103.13 升至 0.103.15。PR46 的 Copilot lock 不混入本候選。
官方產品 CI 在本 fork 被 owner guard 跳過，fork gate 也沒有原生 SDK 驗收能力。
新增本 fork 專用 Windows workflow，分別驗收 Rust、Copilot、Node 原生 SDK。

Node 僅新增 `build:test:ci`／`test:ci` 專用 script，與既有 test 相同的 bundled-dispatchers
建置及全部本機 Node 測試，補上 Cargo locked 與 TAP 報告。既有 build/test 不變。
Windows OPA 使用 repo 既有下載器的固定版本與 SHA256，兩項 OPA 測試不可 skip。
MSVC 環境跨 step 保存；不存在編譯工具或 registry 套件時必須如實失敗。

本決策記錄建立時候選尚未發布。本機無 MSVC，不宣稱 Rust／Node 原生全綠；待 root review 並更新 PR45
後取得三個 hosted Windows job 成功，才具備合併驗收證據。最終 docs／workflow／lock
必須先穩定，再跑本機 canonical fork gate 與輸入 hash；不沿用較早的 gate。

Copilot 首次乾淨 `npm ci` 揭露既有 peer 衝突，eslint-plugin 8.70.1 要求 parser
`^8.70.1`，manifest 卻固定 8.70.0。有限修補將 parser 與必要的同版本 helper 子圖
協調至 8.70.1，保留既有 plugin／TypeScript／Jest 與其他套件版本，不使用 force
或 legacy-peer-deps。handlebars 仍為 4.7.9，PR46 尚待獨立處理。

## 2026-10-11：Linux Docker sandbox 能力判定

PR45 hosted run `38123244870` 的 Rust build 成功，但 agentmesh 測試為 409 passed／
1 failed：`docker_create_session_without_docker` 把成功的 `docker info` 當成可用 Linux
sandbox，建立 `python:3.11-slim` session 失敗且原 assertion 未印出錯誤。
該 runner 為 `windows-2025-vs2026`；官方 image 安裝 Windows Docker CE。原 log 未記錄
實際 daemon `OSType`，不能把 Windows daemon 當成已觀測因果。新增唯讀診斷 step，
由後續 hosted log 提供 `docker info --format '{{.OSType}}'` 的 exit 與輸出。

此 provider 依賴 Linux image、sleep／sh 和 Linux hardening flags，因此只在 info 成功
且 UTF-8 輸出 trim 後精確為 `linux` 時可用。Windows、未知／無效回應、命令失敗均
fail closed；所有 cap-drop、no-new-privileges、read-only、network-none 與資源限制保留。
新增純判定單元測試，既有 lifecycle 測試仍執行可用 Linux 分支或不可用拒絕分支；
不 ignore／skip。Linux 分支失敗時 assertion 必須顯示實際 Err。

本輪本機不執行缺少 MSVC 的 native Cargo；canonical fork gate 不能代替 Rust 新增
測試或 Linux Docker lifecycle。驗收以最終候選 hosted Rust workspace 結果為準，且
Windows unavailable 分支成功不代表 Linux 容器實際 lifecycle 已驗證。既有 Node
125 passed／1 optional OpenTelemetry skip、兩项 OPA 實際 pass 及 Copilot 成功證據保留。

## 2026-10-11：PR46 Copilot handlebars 與 coverage YAML 依賴修補

PR46 保留 bot 的 handlebars 4.7.9→4.7.10 與 minimist dependency edge，先將 owner main
合入原 bot branch；未提交 merge 狀態由 root 完成。只修 Copilot，不包含 TypeScript、
Mastra 或 policy-engine 的其他 alerts。parser／plugin 保持 8.70.1。

Copilot 的 20 moderate audit 節點來自 coverage 開發依賴：
`@istanbuljs/load-nyc-config → js-yaml3 → argparse1 → sprintf-js`。sprintf-js 目前無
官方修補版。load-nyc-config 實際只呼叫 `yaml.load(text)`，可用 scoped override
換成保留該 API 的 js-yaml4，讓 dependency chain 改走無 sprintf-js 的 argparse2。
初始 4.1.1 候選被實際 resolver audit 揭露 high；官方 advisory 另列 repeated aliases、
merge-key chains、omap 及 empty merge sources 的 DoS，修補範圍直到 4.3.2。
因此只將這個 scoped YAML 套件固定為 4.3.2，不使用全域 override、audit fix、force
或 legacy-peer-deps，也不把安全版本下限或 dev scope 當成漏洞已修的證據。

新增 Copilot Jest 維護回歸：真實 loadNycConfig 的 mapping／sequence、YAML extends
與 cwd 正規化，以及 js-yaml CLI help／fixture parse。產品依賴測試只在 Copilot
Jest 跑，不讓 canonical fork gate 要求已安裝這些產品套件。驗收須以最終 manifests／
docs／tests 穩定後的乾淨 npm ci、build、Jest、lock 與 npm ls 無 sprintf、真實 npm audit
及 canonical gate 為準；既有 PR45 原生 Windows 證據沿用，不重跑本機 native builds。

## 2026-10-11：PR47 剩餘 TypeScript、Mastra 與 policy-engine 安全依賴

保留原 bot PR47 的 TypeScript handlebars 4.7.10 與 minimist edge，在未提交 merge
中納入 owner main 3060f55d；有效審查以該 main 為基準，既有 Copilot 修補不重做。
TypeScript coverage 的 load-nyc-config scoped override 使用已修補的 js-yaml 4.3.2，
移除 argparse1／sprintf-js 鏈；parser 由 8.70.0 最小對齊既有 plugin 8.70.1 的 peer
範圍，僅協調該 helper 子圖。新增實際 YAML mapping／sequence、extends／cwd 與 CLI
維護回歸，不升級 TypeScript／Jest 或其他產品依賴。

Mastra core 1.37.1 保持原版，僅將其 gray-matter scoped alias 指向維護中的
`npm:@11ty/gray-matter@3.0.0`。原 gray-matter4 使用 js-yaml3 的 safeLoad／safeDump，
直接套 js-yaml4 會破壞 API；維護 fork 保留 data／content，使用 yaml.load／dump，
其 js-yaml5 實際鎖定 5.4.3，改走 argparse2。移除無效的全域 sprintf-js override。
JavaScript front matter 明確拒絕且不得執行；YAML 日期維持普通字串。新增離線回歸
涵蓋 CJS／ESM、Buffer、ordinary schema、Markdown body、實際 Workspace skill loader
與 JavaScript payload 不執行；不以靜態 alias 或版本下限宣稱相容或漏洞已消除。

policy-engine 僅更新 rustls 0.23.45 與 resolver 所需的 aws-lc-rs 1.18.1、
aws-lc-sys 0.45.0、rustls-webpki 0.103.15、pkg-config 0.3.34，保留原 Windows
dependency edges；registry checksum 與 cargo metadata --locked 驗證鎖檔，不改 crypto
功能或安全 flags。本機缺 MSVC 時不做 native build，須由實際 hosted Node job 驗收。

Windows 產品 workflow 增加 owner 限定的 TypeScript／Mastra Node22 job 與路徑，
保留原三個 job、action pins、唯讀權限、credentials false、OPA 必過與 MSVC／Docker
能力修補。兩個新增 job 各 20 分鐘，具名 step timeout、乾淨 install、build、全套
Jest／Vitest（Mastra 另跑 tsc lint），並拒絕 manifest／lock mutation。不 publish。
所有最終 source／docs／workflow 穩定後才跑 focused workflow 與 canonical gate，
記錄完整輸入與 index 雜湊；兩套實際 npm audit 與 resolved graph 須逐一核對，
raw alerts 降低不是整個 repo 完成的充分證據。此決策建立時候選尚未發布；最終驗收
以 PR47 的實際 Windows jobs 與 owner main 權威安全清冊為準。

### 同候選追加：Mastra legacy provider-utils response limit backport

初版實際 audit 為 3 low，根源為 GHSA-866g-f22w-33x8：response handlers 讀取 body
沒有共同 byte cap，並非 tool approval 漏洞。官方 provider-utils 2.x 最新仍是
2.2.8；ui-utils 1.x 最新 1.2.11 仍依賴它。已修補的 3.0.28 把 safeParseJSON 改成
Promise，而該 ui-utils parsePartialJson 同步讀取 success／value，盲套 major override
會破壞 API。因此保留 core 1.37.1 與 legacy 2.2.8；v5／v6 aliases 僅升官方同 major
3.0.28／4.0.33 及必要 provider 子圖。

依官方 shared bounded reader 修補作本地 backport，僅替換 legacy CJS／ESM 的
三個 buffered JSON／JSON-error／status-error body read；safeParseJSON 與 streaming／
binary 契約不變。有限 8 MiB raw byte cap、header 提前拒絕、實際串流計量、取消與
releaseLock 清理避免無上限 body buffer；保留原 abort／read error，不以 cancel error
掩蓋。新增正常 JSON／UTF-8／error handlers、缺少／低報／無效 header、byte boundary、
oversize cancel、abort、同步 ui-utils parsePartialJson 與 hash-bound patch 回歸。

patch artifact 綁定原始與輸出 SHA256，套用程式另外綁定 artifact SHA256、版本與
固定兩個 module target；全部驗證後才寫入，未知 bytes fail closed，重入可驗證。
本 fork source checkout 使用 explicit patch／check 與 build／lint／test source pre-hook；
Windows ignore-scripts 安裝後同樣必須 explicit 套用。tarball 僅含 dist，沒有 dependency
install／postinstall hook；消費者不繼承 overrides，peer 範圍也不保證本 locked graph。
不宣稱發布套件已套 backport；source 使用者入口與限制寫在 adapter README。
不改 npm version／integrity 以偽造 audit zero，不使用 audit fix、force 或 legacy peer。

raw audit／Dependabot 對 legacy 官方版本仍可能報告 low，須保留原始 exit／nodes；
本地 runtime backport 不等於官方 alert 歸零。不變的 TypeScript 696 tests／audit0、
Cargo checksum／metadata 與原 workflow phase 保留，僅重驗變動後 Mastra 安裝／build／
lint／Vitest／audit、新 install workflow contract 與最終 canonical。所有 source／docs
先穩定，再記錄完整前後 input/index 雜湊；發布前仍須 root code 與 security review。


### 安裝契約 review 補正

移除初版 postinstall：files 僅 dist，發布 tarball 沒有本地 patch script／artifact，
且消費者不繼承 overrides 或固定 core peer graph，不能在 dependency 安裝時強制套用。
保持發布 files 契約，不把 script／patch 塞入 tarball；backport 僅適用本 fork source
checkout 的 locked 開發／驗收 graph。實際 npm pack 回歸核對 packaged manifest 無
install／postinstall 與 files 僅 dist；完整 body-limit／alias 30 tests 安全證據沿用，
只重驗變動的安裝契約、focused workflow 與最終 canonical，保留所有前期證據。


### Git checkout 位元組 binding 補正

初版本地 artifact 為 CRLF，Git 的 text/eol=lf 規則將已提交 blob 正規化為 LF，
造成 raw-byte checksum 在乾淨 checkout 不符。artifact 改用精確 LF bytes，script
固定 SHA256 為 `073ab28e26233ad22400473e0fc95341d6ff2161ab23b33fb87ae7c3d96512a1`。
JSON decoded replacements 與 provider-utils before／after hashes 不變；不放寬校驗，
不修改 Git attributes。回歸驗證 raw 與 Git clean-filter blob identity 一致，另以實際
Git blob／checkout filters 證明 LF bytes 穩定；未知 bytes 仍拒絕，patch 仍可重入。


### TypeScript Linux Docker 能力補正（2026-10-11）

PR47 Windows run 38143204918 的 TypeScript lifecycle 失敗明確顯示 daemon 使用
Windows containers，拒絕 Linux sandbox 的 read-only 選項。Docker info 成功不等於
Linux 能力可用。provider 改以固定 argv、無 shell 查詢 OSType；僅成功狀態、有效
UTF-8 且 trim 後精確 linux 才可建立 session，其餘 fail closed。保留所有 capability、
security、read-only、network 與資源限制。既有 lifecycle 在不可用環境實際斷言 session
拒絕，不以 skip 通關；純回歸涵蓋 Windows、空值、大小寫、錯誤狀態與非法 UTF-8。
本機回歸不代表 Linux Docker 真實 lifecycle 已驗證；產品驗收仍以最終 Windows
workflow 的 TypeScript job 實際結果為準，其餘已成功產品 job 證據保留。

## 2026-10-24：Dependabot 68 筆開放告警（critical 2、high 15、medium 42、low 9）一次處理

**範圍**：全部 68 筆都有修補版，沒有延後項。只動告警 `manifest_path` 對應的 manifest／lock，沒有改產品程式碼。
Code-scanning API 回 `404 no analysis found`（本 fork 沒有 CodeQL 分析結果），沒有可處理的項目。

**決定與做法**（各生態系各一個 commit，同一個 PR）：

- Rust（2 筆 medium，`rustls` GHSA-2mjx-qc3c-rqvc）：`cargo update -p rustls --precise 0.23.45`，
  只改 `policy-engine/examples/coding_agent/app/Cargo.lock`（resolver 同時把 `rustls-webpki` 0.103.13 帶到 0.103.16）
  與 `benchmarks/prompt-injection/harness/agt-rules-baseline/Cargo.lock`。`Cargo.toml` 與 `agent-governance-rust` 的
  精確釘版政策不動：本 fork 不是 crates.io 發佈方，PR45 的精確釘版決定維持。這同時結案 2026-10-09
  「延後 Rustls」那一則：當時以「沒有 toolchain」為由，現在 `~/.cargo` 有 cargo 1.98.1，`cargo update`
  與 `cargo metadata --locked` 可用；仍沒有 MSVC `link.exe`，所以不能 `cargo check`／`cargo test`。
- pip（27 筆：critical 2、high 7、medium 13、low 5）：兩個 `uv.lock` 用 `uv lock --upgrade-package <pkg>==<修補版>`
  （certifi 2026.10.19、hypervisor 另 aiohttp 3.14.4，resolver 順帶 yarl 1.25.1）。兩個 `requirements.txt`
  是人工釘版：cloud-board 的 aiohttp 3.14.4、black 26.10.1、opentelemetry-api／sdk 1.45.1 與
  instrumentation-fastapi 0.66b1（sdk 1.45.1 要求 semantic-conventions 0.66b1，三者必須一起動）；caas 的
  pypdf 6.21.1。選的都是告警列出的最小修補版（instrumentation 例外，由 sdk 約束決定）。
- npm（39 筆，6 個套件）：lock 一律由 npm 重新產生（`--package-lock-only --ignore-scripts`，不用 legacy-peer-deps、
  audit fix、force）。`@vitest/mocker` 是 `vitest` 的精確釘版子依賴，唯一的修補路徑是 vitest 4.1.11 → 4.1.12
  （mcp-server 的 `@vitest/coverage-v8` 是 vitest 的精確 peer，同步 4.1.12）。`vite` 沒有直接依賴，由 vitest
  解析到 8.3.5（在 vitest 允許的 `^8` 內，高於修補版 8.1.6）。mcp-proxy 的 `@modelcontextprotocol/sdk`
  1.31.0 → 1.32.0（精確釘版，取最小修補版）。hono 4.13.13、ip-address 10.7.4、follow-redirects 1.16.1
  是 lock-only 的 `npm update`。

**驗證**：兩個 Rust lock `cargo metadata --locked` 通過；marketplace 327 passed／2 skipped；hypervisor
69 failed／9 errors，與 origin/main 的 lock 逐項相同（既有失敗，非本次造成）；mcp-proxy、copilot 擴充、
copilot-governance、mastra 的 `npm ci`／build／test 通過（mastra 的 pack-contract 測試在本機失敗，是 Git 的
GNU tar 把 `C:` 當遠端主機，System32 的 bsdtar 解 tarball 正常，PR 的 Windows runner 才是依據）；pypdf
6.21.1 以 `PdfReader` 實測 caas 用到的 API。

**既有問題，本次不處理**：

- `agent-os/services/cloud-board/requirements.txt`：`pytest==9.0.3` 與 `pytest-asyncio==1.1.0`（要求 pytest<9）
  互相衝突，原檔就無法解析；`agent-os/services/cloud-board/requirements.lock` 與 `agent-os/modules/caas/requirements.lock`
  落後 `requirements.txt` 很多（例如 aiohttp 3.13.3），不在告警範圍。Dependabot 不讀 `*.lock`，沒有告警。
- `npm audit` 另外報了不在這 68 筆內的 `zod`（GHSA-mrhx-c7xc-m3w5，high）：mcp-proxy、mcp-server、
  mastra、policy-engine/sdk/node 都有，修補版 4.6.6 對 mastra 的 `zod 3.25.76` 是跨 major；
  待 Dependabot 開出告警或
  上游發出 3.x 修補時處理。

**觸發條件**：下一次 Dependabot 告警出現新的 `zod`／`vite`／`vitest` 項目，或 2026-11-01 重新跑
`gh api repos/SanHsien/agent-governance-toolkit/dependabot/alerts?state=open`，開放告警數應為 0（不含上述 zod）。

## 2026-10-24：上游審查第四輪（c3e8229d → 70a4ab8e）

**範圍**：128 個 commit（57 個非依賴）、195 個 PR（`--state all`：142 已合併、7 關閉未合併、46 open，其中 88 筆 Dependabot）、24 個 issue（19 open、5 closed）。水位從 commit `c3e8229d`／PR 4197／issue 4178 推進到 commit `70a4ab8e`／PR 4421／issue 4400。

**方法（結構性論證，PLAYBOOK §2 判準六）**：`git diff c3e8229d origin/main` 在產品碼上的分歧只有 mcp-server 4 個 `src/` 檔、Rust／TypeScript `sandbox*` 與少數測試；產品原始碼與上游 `c3e8229d..upstream/main` 變更檔沒有交集；交集只在非產品檔：`README.md`、11 個 workflow、`docs/i18n/README.*.md`、約 15 個 `package.json`／lock、cloud-board `requirements.txt`、`agent-hypervisor/uv.lock`、3 個 `Cargo.lock`。這些逐一處理（見下表），所以已合併的 commit 以 `git diff c3e8229d upstream/main | git apply --3way` 整批套用（fork 歷史與上游無共同祖先，改用 patch 而非橋接 merge），不逐筆重寫。

**採用（commit 軸）**：57 個非依賴 commit 扣除 TypeScript 7 遷移後的產品修正與功能（agent-sre、agent-hypervisor、agent-mesh、agent-os、agent-compliance、agent-discovery、agent-runtime、agent-sandbox、agent-lightning、agent-learning、haystack-agentmesh、a2a-protocol、dotnet、opencode、claude-code、policy-engine ACS alpha.4），包含 #4361／#4332／#4277（hypervisor denylist 繞過）、#4362（.NET 非 DID principal）、#4124（不可見字元繞過）、#4339（traceparent sampled 位元）。供應鏈 CI 腳本（#4229、#4231、#4213、#4151）一併採用。

**未採用或延後，附理由與觸發條件**：

| 項目 | 結論 | 證據與理由 | 觸發條件 |
| --- | --- | --- | --- |
| TypeScript 7 遷移（#4126、#4127） | 已於 2026-10-25 採用 | 前一輪因 jest 設定缺套件延後；本輪補齊 `@swc/jest`、`@typescript/native` 並重生 lock 後三套件 build／lint 通過、有測試的兩套件全綠，見「2026-10-25：採用 TypeScript 7 遷移」一節 | — |
| 遷移之後的 dev 依賴 PR（`@typescript-eslint`、vitest 5、`@swc/core` 升版等） | 延後 | 非安全修正；fork 維持 `@typescript-eslint` 8.70.1、vitest 4.1.12，只加遷移必要的套件 | 對應套件有安全公告，或 fork 的 Windows gate 能整組驗證時再升 |
| `README.md` 變更（ACS 說明、plugin marketplace 段落） | 不採用 | fork 的 `README.md` 是繁體中文版，衝突取 fork 側 | 維護者要同步英文說明時，改 `README.en.md` |
| 依賴衝突檔（各 `package.json`／lock／`requirements.txt`／`uv.lock`） | 取 fork 側 | fork 已套 2026-10-24 的 #48／#53 安全修補，Dependabot 會對 fork 自己開 PR | Dependabot 對應 PR |
| 三個 `Cargo.lock`（`agent-governance-rust`、`policy-engine`、`policy-engine/examples/coding_agent/app`） | 取上游側／兩側合併 | `tests/ci/test_release_tooling.py::test_acs_registry_pair_and_backend_features_are_consistent` 要求 lock 與 ACS alpha.4 一致；逐套件比對沒有任何版本倒退（rustls 0.23.45／0.23.46），只移除 `serde_yaml`、`unsafe-libyaml`、`ryu` | — |
| 已關閉未合併 #4420、#4344、#4271、#4262、#4246、#4235、#4225 | 不收 | 上游拒收或已由後續 PR 取代：#4344 已由 #4339（fork `agent-sre/.../tracing/__init__.py:108-116`）涵蓋；#4271 由 #4293／#4412 取代；#4262（移除 policy-engine）上游定調為方向但此 PR 載體不對 | #4262 方向若以新 PR 合併，會與 fork 閘門過的 `policy-engine-ci.yml`／`ci.yml` 衝突，屆時重審 |
| open 的功能／重構／CI PR：#4417、#4416（破壞性）、#4407、#4346、#4327、#4292、#4288、#4276、#4275、#4274、#4270、#4269、#4268、#4267、#4261、#4259 | 不採用 | fork 不替上游決定功能。風險：#4407 新增未加 fork 閘門的 `release-stage-label` job 並會讓 `check_no_public_preview.sh` 掃到 fork 檔而失敗；#4259 的 `--sync-registry` 會把 `policy-engine-ci.yml` 手加的閘門洗掉；#4261／#4274／#4292／#4346 若合併會帶入未閘門的 job | 上游合併後，同步時逐一補 fork 閘門 |
| 7 個 open Dependabot PR（#4398 aiohttp、#4379、#4303、#4302、#4301、#4300、#4299） | 不收 | fork 自己跑 Dependabot；aiohttp 已在 3.14.4 | — |

**採用上游尚未合併的 open PR（缺陷在 fork 現碼中實際存在，附修正位置；皆已有各套件測試通過）**：

| PR | 缺陷（fork 檔:行） | 修正 |
| --- | --- | --- |
| #4354（結案 issue #4291） | `agent-mesh/.../governance/policy.py:216-223`、`federation.py:1064-1069` 在引號內也切 `and`／`or`，deny 規則對所有請求命中、allow 永不命中 | 只在引號外切分 |
| #4356（結案 issue #4355） | `agent-hypervisor/.../session/isolation.py:76-85` 不解析 `..`，且用裸 `startswith` 無目錄邊界 | 解析路徑並檢查邊界 |
| #4409 | `agent-runtime/.../deploy.py:176-191` 呼叫端 `env` 可覆蓋 `AGT_*` 治理設定（含 kill switch） | `deploy()` 對含 `=` 的名稱，以及與 `governance_env` 的 7 個固定名稱（`AGT_POLICY_PATH`、`AGT_TRUST_LEVEL`、`AGT_AUDIT_ENABLED`、`AGT_MAX_TOOL_CALLS`、`AGT_RATE_LIMIT_RPM`、`AGT_KILL_SWITCH`、`AGT_RETENTION_DAYS`）同名的變數拒絕（`ValueError`）；其他 `AGT_*` 名稱照放行；內部呼叫端無此用法 |
| #4284 | `agent-os/.../mcp_security.py:805` 忽略設定的 `privilege_escalation` 樣式 | 使用設定 |
| #4282、#4283、#4234 | Go：`policy.go:450` 整數條件永不匹配；`identity.go:41` 壞金鑰長度 panic；`sandbox.go:266` docker exec 不吃 `TimeoutSeconds` | 補整數比較、長度檢查、逾時 |
| #4285、#4233、#4226、#4232 | `token_budget.py:105` 進度條除法應為乘法；`rate_limiter` docstring 與程式矛盾；`oci-manifest.ts:18` 不存在的 OCI v2 media type；`context-poisoning.ts:122` 寫死 `MAX_ENTRIES_PER_KEY` | 各一行級修正 |
| #4324、#4325（移植後套用） | `agent-discovery/cli/main.py:145,237` 掃描不存風險標籤與狀態；`config.py:156` Windows 反斜線使巢狀設定檔匹配失敗（Windows 專屬） | 補存檔、改用 posix 路徑；#4325 的第 3 個 hunk 與已採用的 `DOCKER_AGENT_PATTERNS` 變更衝突，已手動移植 |
| #4418 | `agent-lightning/.../reward.py:168` multiplicative 模式回報的不是實際套用的懲罰 | 回報實際值 |

這批會讓 fork 與上游短暫分歧；上游合併同一修正時，下次同步以上游版本為準。CHANGELOG 類檔案刻意不套（與 fork 的 CHANGELOG 衝突，且這些條目不屬於 fork 的變更紀錄）。

**WATCH（缺陷在 fork 存在或可能存在，暫不採用）**：

- #4411（結案 issue #4400）：補 `ExcessivePrivilegeEvaluation` 剩餘缺口（空白、list、巢狀、`admin:*`、大小寫鍵；`agent-learning/.../evaluation.py:224,236-245,563`），但語意放寬（含 `*` 的任何字串都算高權限；非字串葉節點 fail closed）。觸發：上游合併。
- #4286：`extractSqlFacets` 對 UNKNOWN 動詞回空 facets，會讓以表名為鍵的 deny 規則抓不到該類語句，需改以 `verb==UNKNOWN` 規則。觸發：上游合併並說明遷移。
- #4279：OpenCode `session.created` 移入 `event` hook（`agent-governance-opencode/lib/index.mjs:80`）；OpenCode 是否有該 hook 鍵的依據是文件，未實跑。觸發：能實跑 OpenCode 時。
- #4419：`total_reward` 變更同時改規格步驟順序（目前程式符合 AGENT-LIGHTNING-FAST-PATH-1.0 第 8 步先於第 11 步）。觸發：上游規格與程式一起合併。
- #4421／#4377（`agt-policies` 遷移器強化，互相衝突、各 +800 行）、#4376（webhook SSRF 守衛，+1791 行，預設擋內部端點；fork 的 webhook URL 來自自己的設定，不是不可信輸入）、#4320（MCP 簽章，破壞性、`CHANGES_REQUESTED`、依賴未合併的 #4132，對應 issue #4199）。觸發：上游合併其一／fork 允許不可信方設定 webhook URL。
- issue #4343（Claude Code plugin 對每個工具呼叫引數跑 `McpSecurityScanner`，`agent-governance-claude-code/lib/policy.mjs:358,497`）：fork 仍存在，無上游修正 PR；#4372（`AgentControl` 無 `close()`，`policy-engine/sdk/python/.../_orchestration.py`）、#4363（功能提案）。觸發：上游出修正 PR。
- issue #4331、#4334、#4335、#4357、#4358 已由 #4332、#4339、#4340、#4362、#4361 修掉（逐項在 fork 程式確認）；#4217、#4230、#4298、#4342、#4371、#4373、#4374、#4375、#4378、#4281、#4345、#4198 為 RFC／提案／維運，無動作。

**fork 閘門提醒**：本輪新增的兩個 job（`docs-quality.yml` 的 `owasp-badge`、`supply-chain-check.yml` 的 `cargo-source-policy`）已補 `github.repository == 'microsoft/agent-governance-toolkit'` 閘門。注意 `tools/tests/test_fork_overlay.py` 只檢查檔案內有無閘門字串，不是逐 job 檢查，不能當作閘門齊全的證據，審查才抓到缺口。同步 #4318 時 `docs/i18n/README.zh-TW.md` 的 OWASP 徽章一併改為 `7_Full,_3_Partial`（`python -I scripts/docs/check_owasp_badge.py --root .` 通過）。上游 alpha.4 刪掉了 `policy-engine/sdk/rust/Cargo.toml` 內「OPA runtime env 會讀到主機秘密」的 SECURITY 註解，風險本身未被 alpha.4 修掉，留在此處備查。上游尚未合併的 #4261／#4274／#4292／#4346 若合併，同步後要補 `github.repository == 'microsoft/agent-governance-toolkit'` 閘門。

## 2026-10-25：採用 TypeScript 7 遷移（#4126）

前一輪延後的 #4126／#4127 本輪補齊後採用。#4127 的供應鏈驗證腳本前一輪已隨整批套用在 fork；#4126 的三個套件（`agent-governance-typescript`、`agent-os/extensions/copilot`、`agent-os/extensions/mcp-server`）改用 `@typescript/native`（`npm:typescript@7.0.2`）編譯，`typescript` 別名到 `@typescript/typescript6@6.0.2` 供 lint 使用，jest 改 `@swc/jest`。

- 依賴版本保持 fork 側（`@types/node` 26.6.2、`@typescript-eslint` 8.70.1、vitest 4.1.12），只加遷移必要套件；三份 lock 以 `npm install` 重生。
- 移除 `ts-jest` 連帶移除 `handlebars`（它只是 ts-jest 的間接依賴），所以兩個 `coverage-yaml.test.ts` 的斷言從「handlebars 4.7.10」改為「lock 內無 handlebars」。
- 驗證：三套件 `build`／`lint` 通過；typescript 712 tests、copilot 17 tests 全綠；`check_lockfile_integrity`、`check_install_scripts --strict`、`check_release_age`、`check_dependency_confusion --strict` 通過；`scripts/tests`＋`tests/ci` 失敗集合（9 項）與 main 逐項相同。
- 依賴審計：`docs/dependency-audits/2026-09-24-typescript-7-toolchain.md`（取自上游）。

## 2026-10-26：補審 PR #4422–#4423、issue #4424–#4425

commit 水位不變（`70a4ab8e`，上游無新 commit）；PR 水位 4421 → 4423、issue 水位 4400 → 4425。

| 項目 | 結論 | 證據與理由 | 觸發條件 |
| --- | --- | --- | --- |
| PR #4422（agent-lightning `policy_penalty` 對 dict 違規取 severity） | 採用（移植） | fork `reward.py` 以 `getattr(violation, "severity", ...)` 讀取，dict 一律得 medium 懲罰；重現測試在舊碼失敗。只移植程式與測試，規格文件 `AGENT-LIGHTNING-FAST-PATH-1.0.md` 與 CHANGELOG 不動 | 上游合併後以上游版本為準 |
| PR #4423（ACS pre/post tool committed effects 測試） | 不採用 | 只加測試，fork 不跑 policy-engine 該套測試 | — |
| issue #4424（`run_tool` 在 `post_tool_call` 未綁定時先執行工具再拒絕） | WATCH | 行為屬 fail-closed 設計（#3528），提案是補文件並可選提早失敗；尚無修正 PR | 上游出修正 PR |
| issue #4425（8 個範例的 requirements 釘舊套件，缺 `agent_control_specification`） | WATCH | 範例相依問題，fork 不跑這些範例；尚無修正 PR | 上游出修正 PR，或 fork 要驗收這些範例時 |


## 2026-10-26（補）：上游 2 個新 commit、PR #4427、issue #4426

commit 水位 `70a4ab8e` → `46b370e7`（上游 `6dc2093e`、`46b370e7`）；PR 水位 4423 → 4427、issue 水位 4425 → 4426。PR #4427 依 PLAYBOOK 判準八取目前 head `bc596b0410d6a3d21978c7a82c70a16724d37e98`（單一 commit，359 行 diff）掃描：無長空白夾帶內容、無超過 300 字元的行、無 `eval`／`exec`／`subprocess`／長 base64 或 hex；唯一的 `base64` 是測試用的簽章編碼。

| 項目 | 結論 | 證據與理由 | 觸發條件 |
| --- | --- | --- | --- |
| commit `6dc2093e`（#4418，agent-lightning multiplicative 模式回報實際懲罰） | 已存在，補規格文件 | 程式與測試 2026-10-24 以 open PR 形式採用：`reward.py` 與 `tests/test_lightning_comprehensive.py` 和上游 `main` 逐位元組相同（`git diff HEAD upstream/main -- <file>` 該測試檔為空；`reward.py` 唯一差異是本 fork 領先的 #4422 dict severity，見上一節）。fork 缺的只有規格文件段落：`docs/specs/AGENT-LIGHTNING-FAST-PATH-1.0.md` 第 6.5 節仍寫舊的「penalty 一律取自 severity 表」，與已採用的程式矛盾，本輪從上游 `main` 取該檔（上游與 fork 的差異就只有這個 commit 的 11 行／5 行，無 fork 分歧）。CHANGELOG 條目照慣例不套 | — |
| commit `46b370e7`（#4259，`generate_workflows.py --sync-registry`） | 不採用 | 上一輪就預判過它的風險，本輪實測：(1) fork 的 `generate_workflows.py --check` 在現況已紅（`policy-engine-ci.yml (out of date, run --write)`），原因是 fork 手加了 `github.repository == 'microsoft/agent-governance-toolkit'` 閘門，生成器不知道；`--sync-registry` 結尾會呼叫 `--write` 路徑，會把這些閘門洗掉。(2) 上游 `tests/ci/test_generate_workflows.py` 新增的 4 個符號連結測試（`test_sync_registry_refuses_symlinked_registry_path`、`test_intra_repo_symlinked_composite_file_is_rejected`、`test_symlinked_composite_actions_dir_is_rejected`、`test_composite_action_symlink_escape_is_rejected`）在本機 Windows 用 `Path.symlink_to` 直接拋 `OSError: [WinError 1314]`（沒有建立符號連結的權限），也沒有 `skipif`；套用後 `pytest tests/ci/test_generate_workflows.py` 由 2 failed／14 passed 變成 6 failed／30 passed。(3) 該工具是 opt-in，fork 的 `ci-generation-check.yml` 已被 `github.repository` 閘門擋掉，fork 不跑它。 | 把 fork 閘門做進 `.github/ci/workflows.toml` 清單、讓 `--check` 在 fork 轉綠；或上游讓符號連結測試在無權限時 `skip`。屆時整批取上游版本 |
| PR #4427（`agentmesh-integrations/parmana-trust-verify`，新增第三方 Parmana trust-record 驗證整合；7 檔 +317） | 不採用 | 新增整合套件，不是缺陷修正；依賴 PyPI 上的外部套件 `parmana-verifier`，會進 fork 的依賴新鮮度與供應鏈閘門，而 fork 沒有任何使用 Parmana 的呼叫端（`git grep -il parmana` 除本節外無命中）。fork 不替上游決定新增哪些第三方整合；首次貢獻者、尚無 review | 上游合併，且 fork 有實際要驗證 Parmana 記錄的使用者 |
| issue #4426（RFC：ApprovalResolution 的 detached Ed25519 簽章，ADR-0030 選用延伸） | WATCH | RFC，沒有缺陷、沒有修正 PR；提案預設關閉、不動 hash chain，金鑰管理明列為範圍外 | 上游出實作 PR；屆時看 Python 與 .NET 的簽章欄位是否一致 |

## 2026-10-28：上游審查第五輪（46b370e7 → 9bfdd5f4）

**範圍**：37 個 commit、40 個 PR（#4428–#4467，`--state all`：34 已合併、5 open、1 已關閉未合併）、0 個新 issue（上游最新 issue 仍是 #4426）。水位：commit `46b370e7` → `9bfdd5f4`、PR 4427 → 4467、issue 4426 不變。

**方法**：先量分歧（PLAYBOOK §2 判準六）。`git diff --stat upstream/main HEAD -- <產品目錄>` 仍有 79 個檔案分歧（上一輪採用的 open PR 修正、TypeScript 7 遷移、依賴鎖檔），所以不能用結構性論證，逐筆處理：37 個 commit 中 33 個是 Dependabot 依賴升版（PR #4429–#4466），4 個是產品修正（#4409、#4419、#4422 是水位之前的 PR，#4460 在範圍內）；40 個 PR 中 34 個已合併（33 個依賴升版加 #4460）、3 個是 open 的 Dependabot PR（#4431、#4453、#4467），其餘 3 個（#4428、#4461、#4464）逐筆讀 diff。三個仍開著或被關閉的 PR 依判準八取目前 head 並掃描：#4428 `919e9262`、#4461 `d10a479e`、#4464 `6159f330`，另掃三個 open 的 Dependabot PR（#4431 `1b35880a`、#4453 `249181b6`、#4467 `a2ece0cb`），皆無長空白夾帶內容、無 `eval`／`new Function(`／`globalThis`、無長 base64／hex；超過 300 字元的行都是 CHANGELOG 條目。

### 採用

| 項目 | 結論 | 證據 | 重看條件 |
| --- | --- | --- | --- |
| commit `e490800`（#4460，agent-sre 實驗流量依相對權重分配） | 採用（取上游版本） | fork `experiments/__init__.py:143,146` 用 `random.random()` 對未正規化的權重累加：三個預設權重 0.5 的變體，第三個永遠拿不到流量。上游新增的 4 個流量測試在舊碼 3 個失敗，換上游實作後 21 個全過（連跑 3 次） | — |
| commit `9bfdd5f`（#4419，`GovernedEnvironment.total_reward` 含成功獎勵） | 採用（取上游版本，含規格文件） | fork `environment.py:306` 在加入 `success_bonus`（`:325`）之前就累計 `total_reward`，回合總報酬少算每個乾淨步驟的 10.0。上一輪 WATCH 的觸發條件是「上游規格與程式一起合併」，這次一起合了：`docs/specs/AGENT-LIGHTNING-FAST-PATH-1.0.md` 與程式都取上游，fork 在這些檔上的分歧只剩上一輪的 #4422 註解。新測試在舊碼失敗，agent-lightning 全套 211 passed／1 skipped | — |
| commit `c3f0555`（#4422，`policy_penalty` 對 dict 違規取 severity） | 已存在，補註解與上游測試 | 2026-10-26 已移植邏輯；這次取上游 `reward.py`（差異只有 docstring 與註解）與 `test_lightning_comprehensive.py` 的 3 個測試。fork 自己的 `tests/test_policy_penalty_dict.py` 保留（重複但無害） | — |
| commit `fcc8eb1`（#4409，DockerDeployer 的 `env` 不得覆蓋治理設定） | 已存在 | 2026-10-24 以 open PR 形式採用；`git diff HEAD upstream/main -- deploy.py tests/test_deploy.py` 為空，逐位元組相同 | — |
| PR #4461（agent-sre GitOps `RolloutSpec.to_dict()` 寫 CRD 欄位名；open，上游作者被要求再 rebase） | 採用上游尚未合併的 open PR（移植程式與測試，CHANGELOG 不動；`.cspell-repo-terms.txt` 補 `gitops`） | fork `gitops.py:95-96` 寫 `duration_seconds`／`manual_gate`／`comparator`，而 reconciler `k8s/__init__.py:328-340` 讀 `durationSeconds`／`manualGate`／`operator`，所以 GitOps 規格經 reconciler 讀回來時步驟間隔變預設 3600、人工閘門消失、回滾運算子變 `gte`。PR 的 2 個新測試在 fork 現碼失敗，套用後 agent-sre 全套 1413 passed，失敗與錯誤集合與套用前逐項相同（皆為本機缺 otel／langfuse／openlit 套件）。上游合併同一修正時以上游版本為準 | 上游合併或改寫此修正 |

### 不採用或 WATCH

| 項目 | 結論 | 證據與理由 | 重看條件 |
| --- | --- | --- | --- |
| PR #4428（`AgentControl.run_tool` 在 `post_tool_call` 未綁定時先拒絕、不執行工具；對應 issue #4424；open，Ricky-G 已 approve） | WATCH（adoption pending，本機無法驗證） | 缺陷在 fork 存在：`policy-engine/sdk/python/agent_control_specification/_orchestration.py:301-363` 與上游逐位元組相同，`run_tool` 先執行工具、再收到 `post_tool_call` 的拒絕。PR 改 `_orchestration.py`（+90）、`_types.py`、3 份文件、1 個 308 行測試。這個 SDK 的測試要先建出 Rust 原生擴充 `_native`（`pytest tests/test_orchestration.py` 在 collection 即 `ImportError: cannot import name '_native'`），本機沒有 `cargo`／`maturin`，無法在採用前跑測試；fork 目前也沒有任何呼叫端依賴這條路徑 | 上游合併；或本機／CI 能建出 `_native` 再移植 |
| PR #4464（`AgentControl.close()` 與 context manager；對應 issue #4372） | 不收 | 已關閉未合併，作者 MaryamIjazMaryam 自己關閉，PR 本文是未填的範本；是新增 API 而不是修正，測試同樣需要 `_native`。issue #4372 維持 WATCH | 上游出合併的修正 PR |
| PR #4431（Rust `serde-saphyr` 1.2.0 → 2.0.0，open） | 不採用 | 主版本升級，改 `Cargo.toml`／`Cargo.lock`（+32/-5）；fork 在 `agent-governance-rust/Cargo.toml:29` 精確釘 `=1.2.0`，主機沒有 `cargo` 無法建置驗證。fork 自己跑 Dependabot | fork 的 Dependabot 對應 PR，且 Windows gate 能建置 |
| PR #4453（pypdf 6.19.0 → 6.21.2，open） | 已存在 | fork `agent-os/modules/caas/requirements.txt:4` 已是 `pypdf==6.21.2` | — |
| PR #4467（agent-hypervisor `certifi` 2026.5.20 → 2026.10.18，open） | 不採用 | 該 PR 的目標版本比 fork 低：fork `agent-hypervisor/uv.lock:348` 已是 `2026.10.19`，PR 是 225/189 行的整份 lock 重生 | — |
| 33 個已合併 Dependabot commit／PR（#4429、#4430、#4432–#4452、#4454–#4459、#4462、#4463、#4465、#4466） | 不收 | 沿用前幾輪的結論：fork 自己跑 Dependabot，鎖檔衝突取 fork 側。逐項比對 fork 現況：已持有的有 setuptools 84.1.0（`requirements/ci-build.txt:4`、`agent-learning/pyproject.toml:2`）、`fast-uri` 3.1.9（mcp-server、mcp-proxy、mastra 三份 lock）、`body-parser` 2.4.0／1.20.9（copilot、mcp-server、mcp-proxy、api 的 lock）、`zod` 4.6.7（mcp-proxy）、certifi 2026.10.19。落後的只有：Rust `cedar-policy`（`Cargo.toml:18`，`=4.13.0` → 4.14.0）、`regorus`（`:26`，`=0.12.0` → 0.13.0），這兩個是精確釘版的 minor 升級，沒有 `cargo` 無法建置；`gh-action-pypi-publish` 1.14.2（`publish.yml:350,444`，該 workflow 閘在官方 repo，fork 不跑）；.NET `Microsoft.Agents.AI` 1.22.0、`Microsoft.Extensions.DependencyInjection` 10.0.12、`Microsoft.NET.Test.Sdk` 18.10.1、`Microsoft.SourceLink.GitHub` 10.0.401；mcp-server 的 `zod` 4.6.6；Python 開發工具的宣告下限（`fastapi>=0.143.0`、`hypothesis>=6.169.0`、`opentelemetry-sdk>=1.44.0`、`setuptools>=84.0.0`）。後者是相容性承諾，不為了追新而調高（PLAYBOOK §1）。以上只比對 fork 現況與上游目標版本，本輪沒有逐項查安全公告，所以不主張這些落後是安全無關 | 對應套件有安全公告，或 fork 的 Dependabot 開出 PR |

### 順帶記錄

- `agent-governance-python/agent-sre` 全套測試在本機有 18 failed／11 errors，來源是缺 `opentelemetry`、`langfuse`、`langsmith`、`openlit` 套件（採用前後集合逐項相同），不是本輪改動造成。
- `tools\dev_check.ps1` 的「fork-divergent product code」只列 `test_mcp_auth_enforcement.py`；上一輪與本輪採用的 open PR 修正（#4354、#4356、#4461 等）的測試沒有列入。這是既有缺口，需要先決定 agent-sre 等套件的測試依賴怎麼在 Windows gate 安裝，列為需維護者決定的事。

## 2026-10-28：Dependabot 15 筆新告警（rustls 8、qs 4、deepmerge 2、dnspython 1）

**成因**：不是 `6e3b703a`、`40800add` 造成。這兩個提交只動 `.github/workflows/fork-product-windows.yml`、`FORK.md`、`docs/fork/DEVELOPMENT.md`、`tools/tests/`，沒有碰任何 manifest 或 lock。告警來自新發佈的公告：dnspython GHSA-45c3-73f7-pv4m（2026-10-27 15:37Z，high）、rustls 四則 GHSA-h2v8-394m-p7vv／c8m5-c952-6cm4／w44r-93j7-qv28／vp88-798v-h67f（16:08Z 前後，low×3、medium×1）、qs GHSA-6pq8-jhm2-2vcw（16:10Z，medium）；GitHub 在 2026-10-28 07:03Z 一次建立。deepmerge GHSA-gcqx-w48m-w2h4 公告是 2026-09-18，同一批建立。10-24 清掉的 68 筆當時沒有這些公告，所以「開放告警歸零」的前提是公告不再新增。

**做法**（依 2026-10-24 的慣例：fork 自己改告警 `manifest_path` 對應的 lock，選最小修補版）：

- rustls 0.23.45 → 0.23.46（`cargo update -p rustls --precise 0.23.46`）：`agent-governance-rust/Cargo.lock`、`policy-engine/Cargo.lock`，各只改 rustls 的 version 與 checksum 兩行，`Cargo.toml` 不動。`policy-engine/examples/coding_agent/app/Cargo.lock` 已是 0.23.46。`benchmarks/prompt-injection/harness/agt-rules-baseline/Cargo.lock` 仍是 0.23.45：沒有告警，而且該 lock 落後 `Cargo.toml`，`cargo update -p rustls` 會連帶改 56 行（thiserror、移除 unsafe-libyaml 等），超出告警範圍，所以還原不動。
- qs 6.16.0／6.15.2 → 6.16.1：copilot 擴充與 `agent-mesh/services/api` 原本就有精確釘版 override（`"qs": "6.16.0"`），改成 `"6.16.1"`；mastra-agentmesh 與 `policy-engine/sdk/node` 沒有 override，依同一慣例新增 `"qs": "6.16.1"`。不用 `npm update`，因為它會挑 6.17.0（2026-10-27 才發佈，不到 7 天冷卻期）。lock 由 `npm install --package-lock-only --ignore-scripts` 重生；`policy-engine/sdk/node` 連帶 `side-channel` 1.1.0 → 1.1.1（qs 6.16.1 的依賴要求）。
- dnspython 2.8.0 → 2.9.0：`agent-hypervisor/uv.lock` **只手術式替換 dnspython 一個區塊**（版本、sdist、wheel 的 URL 與 sha256，與 PyPI JSON 逐項相符）。原因：此 lock 自 `2c18a903` 之後就落後於 `pyproject.toml` 的 dev 下限（fastapi、hypothesis、mypy、pydantic、ruff、uvicorn），`uv lock --upgrade-package dnspython==2.9.0` 會把整份 lock 重生（841 行，ruff 0.16→0.17、pydantic-core 2.46→2.50 等）。重生區塊取自該指令的輸出，其餘不動；`pyproject.toml` 沒有改，也沒有提高任何宣告下限。2.9.0 需要 Python ≥3.11，與 `requires-python = ">=3.11"` 相符。

**驗證**：

- Rust：兩個 lock `cargo metadata --locked` 通過；`agent-governance-rust` `cargo test --locked` 414＋24＋13＋6＋1 全過（Windows MSVC 工具鏈現在可用，`cargo check` 也通過）；`policy-engine` `cargo test --locked --workspace --no-fail-fast` 144 passed／5 failed，與還原原 lock 後的基準逐項相同（5 個都是 `*zero_config*`／`real_*` 測試；本機 PATH 沒有 `opa`，推測與此有關，未逐一驗證原因，重點是前後集合相同）。
- npm：五個 lock 都 `npm ci --ignore-scripts` 乾淨；copilot build＋Jest 17 passed；mastra patch 檢查、build、`tsc --noEmit`、vitest 31 passed（`pack-contract` 在 Git 的 GNU tar 下失敗，是 2026-10-24 已記的環境問題，PATH 前置 System32 的 bsdtar 後通過）；`services/api` build＋測試 11 passed。`policy-engine/sdk/node` 只驗 `npm ci` 與 `npm ls qs`，沒有跑 `build:test`（需要 napi 原生建置與固定 OPA），qs 只經 `@modelcontextprotocol/sdk` 的 express 進入。
- Python：hypervisor 在 dnspython 2.8.0 與 2.9.0 下 `pytest tests` 都是 90 failed／571 passed／9 errors，集合相同，是既有失敗（乾淨 venv 缺鎖定版本）。

**延後：deepmerge（2 筆，GHSA-gcqx-w48m-w2h4，low）**：`agent-governance-typescript/package-lock.json` 與 `agent-os/extensions/copilot/package-lock.json`。影響版本 4.2.0–4.3.1，`npm view deepmerge versions` 最新就是 4.3.1，**沒有修補版**。scope 是 development，唯一路徑是 `jest` → `@jest/core` → `jest-config` → `deepmerge@4.3.1`，只在測試時執行，不進發佈物。不用 override 換成別的套件（deepmerge 的 API 會被 jest-config 直接呼叫，換掉等於 fork jest）。告警維持 open，不 dismiss。**重看條件**：①npm 出現 deepmerge > 4.3.1；②`jest-config` 升版後不再依賴 deepmerge（`npm ls deepmerge` 為空）；③Dependabot 對這兩筆列出 `first_patched_version`；④任何一個路徑變成 runtime（非 development）依賴。

> **已被 2026-11-08 取代**：本段「告警維持 open，不 dismiss」的裁決已改為 dismiss，見下方「2026-11-08：deepmerge 告警 #292／#286 改為 dismiss（tolerable_risk），不再維持開啟」。

**既有問題，本次不處理**：`agent-hypervisor/uv.lock` 與 `pyproject.toml` 的 dev 下限不同步（見上），下次因告警必須重生 lock 時一併處理，並單獨審視 mypy／ruff／pydantic 的跳版。

## 2026-10-29：deepmerge 延後項目重查

**範圍**：在 `ef6ee043688861922d852bc972b18ef852b1c5e2` 工作樹重新查核前節延後裁決；查詢時間為 2026-10-29（Asia/Taipei）。本次只更新維護文件，不修補產品行為。

**修補訊號**：

- `gh api 'repos/SanHsien/agent-governance-toolkit/dependabot/alerts?state=open' --paginate` 成功（exit 0）。全部開放告警仍只有 #292（`agent-governance-typescript/package-lock.json`）與 #286（`agent-governance-python/agent-os/extensions/copilot/package-lock.json`）；兩筆皆為 `GHSA-gcqx-w48m-w2h4`、low、development、transitive，`first_patched_version: null`，影響範圍 `>= 4.2.0, <= 4.3.1`。
- `npm view deepmerge versions --json` 成功（exit 0），結尾為 `4.3.0`、`4.3.1`，沒有更高版本。[GitHub 公告](https://github.com/advisories/GHSA-gcqx-w48m-w2h4) 同樣顯示 Patched versions 為 None；公告最後更新為 2026-10-27。

**依賴用途**（Node `v26.12.1`、npm `11.20.0`）：

- 兩套件起初尚未安裝依賴，`npm ls deepmerge` 都顯示 `(empty)` 並 exit 1；不能據此判定依賴已移除。
- 分別執行 `npm ci --ignore-scripts --no-audit --no-fund --prefix agent-governance-typescript` 與 `npm ci --ignore-scripts --no-audit --no-fund --prefix agent-governance-python/agent-os/extensions/copilot`，皆 exit 0，分別安裝 400 與 522 個套件；manifest 與 lock 未變更。
- 分別執行 `npm ls deepmerge --prefix agent-governance-typescript` 與 `npm ls deepmerge --prefix agent-governance-python/agent-os/extensions/copilot`，皆 exit 0，只有以下開發依賴路徑：

```text
jest@30.4.2 -> @jest/core@30.4.2 -> jest-config@30.4.2 -> deepmerge@4.3.1
```

- 同兩個指令加上 `--omit=dev` 後皆為 `(empty)`、exit 1（npm 表示沒有匹配套件，並非安裝失敗）；正式執行依賴不含 deepmerge。兩套件的 `src/` 也未找到 deepmerge 引用。

**裁決**：原有四項重看條件皆未成立，繼續延後；兩筆告警保留 open，不 dismiss、不替換 API、不重生 lock。已完成的是本次重查，並非漏洞已修復。後續仍依前節四項條件重看，不另立待辦清單。（**已被 2026-11-08 取代**：改為 dismiss，見「2026-11-08：deepmerge 告警 #292／#286 改為 dismiss」。）

## 2026-10-30：policy Python SDK 原生擴充（_native）Windows 建置能力盤點

**背景與範圍**：
路線圖「盤點 Windows gate 是否能建出 policy Python SDK 原生擴充」旨在確認本機／Windows 環境是否能建出 `policy-engine/sdk/python` 的 Rust 原生擴充 `_native`，為後續採用 PR #4428（`AgentControl.run_tool` 在 `post_tool_call` 未綁定時提前拒絕）提供驗收前提（對應 issue #4424、PR #4428；前次記錄見 2026-10-28 第 703 行）。盤點範圍限於 SDK 原生擴充建置與 `tests/test_orchestration.py` 驗收，不包含 PR #4428 的代碼移植，不宣稱已採用修正。

**前置依賴盤點**：

1. **MSVC C/C++ 工具鏈**：
   - 需安裝 Visual Studio 2022 C++ Build Tools（本機 `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools`，MSVC v14.44）。
   - 建置時需載入 DevShell（`Common7\Tools\Microsoft.VisualStudio.DevShell.dll`），確認 `cl.exe` 與 `link.exe` 可用。
   - 需指定 `CARGO_TARGET_X86_64_PC_WINDOWS_MSVC_LINKER` 指向 MSVC x64 linker，避免使用非 MSVC linker。
2. **Rust 工具鏈**：
   - 本機已安裝 cargo 1.98.1、rustc 1.98.1（`x86_64-pc-windows-msvc`），位於 `~/.cargo/bin`。
   - 執行建置前須將 `~/.cargo/bin` 置於 `PATH`。
3. **Python 與建置工具**：
   - Python ≥ 3.11（實測 Python 3.14，patch 版本推定，見下）。
   - 依 `pyproject.toml` 要求安裝 `maturin==1.8.7`、`pyyaml>=6.0`。
   - 關鍵注意事項：`maturin` 在 PEP 517 build hook 內部透過 subprocess 呼叫 `maturin` CLI，因此虛擬環境的 `Scripts` 目錄必須包含在 `PATH` 中，否則會報 `FileNotFoundError: [WinError 2]`。

**建置與驗證過程**：

1. 建立乾淨隔離環境於系統臨時目錄（`$env:TEMP\agt_policy_sdk_env`，事後該目錄已不存在），安裝 `maturin==1.8.7`、`pytest`、`pyyaml`。
   - 推定 base Python 為 `C:\Python314\python.exe`（現為 3.14.10；建置 PATH 含此目錄、測試 pyc 為 cpython-314；venv 已刪，無法回證確切 patch 版本）；建 venv 的確切指令當時未記錄，一般形式為 `C:\Python314\python.exe -m venv $env:TEMP\agt_policy_sdk_env`。
   - VS 安裝路徑以 `vswhere -all -products '*' -property installationPath` 查得 `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools`；進 DevShell 的形式為 `Import-Module "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"; Enter-VsDevShell -VsInstallPath "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools" -DevCmdArguments '-arch=x64'`（路徑已驗證存在，當時實際輸入的字串未記錄）。
   - 同機存在的 linker：`C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\link.exe`，`CARGO_TARGET_X86_64_PC_WINDOWS_MSVC_LINKER` 應指向它；當時實際設定值未記錄。
   - 建置時 PATH 前段（取自 `policy-engine/target/release/build/ring-*/output`）：cargo 自加的 target 與 rustup 路徑之後，依序為 `%TEMP%\agt_policy_sdk_env\Scripts`、`%USERPROFILE%\.cargo\bin`、MSVC 14.44.35207 `bin\HostX64\x64`，之後是 VS 工具路徑；`C:\Python314` 在其後。
   - 現存產物佐證：`policy-engine/target/wheels/agent_control_specification-0.4.0b0-cp311-abi3-win_amd64.whl`、`policy-engine/target/maturin/_native.dll`。
2. 在 `policy-engine` 根目錄執行：
   `pip install --no-build-isolation ./sdk/python`
   成功建置出 ABI3 wheel：`agent_control_specification-0.4.0b0-cp311-abi3-win_amd64.whl`（3.85 MB），並成功安裝至隔離環境。git 追蹤檔案無變動；建置產物 `policy-engine/target/` 與測試快取留在 .gitignore 範圍內。
3. 匯入驗證：
   `python -c "import agent_control_specification._native as _native; print(_native.NativeRuntime)"`
   成功匯入 `_native.pyd`，確認 `NativeRuntime` 類別正常載入，未出現 `ImportError: cannot import name '_native'`。
4. 測試驗收：
   在 `policy-engine/sdk/python` 執行 `pytest tests/test_orchestration.py -v`：
   12 passed in 0.21s，全數通過。
5. 完整測試套件前置依賴補充盤點：
   執行 `pytest tests -q --tb=short`（全套 347 測試）：
   299 passed、42 skipped、6 failed。
   失敗的 6 筆全數集中於 `tests/test_validation.py`，原因為系統 `PATH` 缺少 `opa.exe`（錯誤訊息為 `OPA validation failed: program not found`），與既有 Rust policy-engine 狀態一致。`test_orchestration.py` 本身不依賴 OPA，可獨立全數通過。

**裁決**：
- 實機確認 Windows 環境具備建置 policy Python SDK 原生擴充 `_native` 並通過 `test_orchestration.py` 的完整能力。
- 解除 PR #4428（run_tool 提前拒絕修正）原先「本機無法驗證 _native」之封鎖條件，待後續任務進一步執行 PR #4428 的採用與驗證。本盤點不宣稱已採用該修正。

## 2026-10-31：採用 PR #4428（run_tool 提前拒絕修正）

**背景與範圍**：
對應 issue #4424、上游 PR #4428（`AgentControl.run_tool` 在 `post_tool_call` 未綁定時先拒絕、不執行工具；open，Ricky-G 已 approve）。在未修復前，`AgentControl.run_tool`（以及 `protect_tool` 與 MCP、LangChain 等 adapter）在 manifest 未綁定 `post_tool_call` 時，會先執行工具 callable 產生副作用，隨後才因未綁定干預點拋出 `AgentControlBlocked`（`runtime_error:intervention_point_unknown`），導致外部呼叫端收到阻擋錯誤但工具已實際被執行，且重試可能導致副作用重複發生。前次盤點（2026-10-30）已解除建置封鎖，本次任務進行移植、驗證與採用。

**缺陷重現與驗證**：

1. **缺陷重現**：
   - 先將 PR #4428 的新測試檔案 `policy-engine/sdk/python/tests/test_run_tool_unbound_post.py` 移植至工作樹，在未修改 `_orchestration.py` 的現碼上執行 `pytest`。
   - 實測結果：13 項測試中 4 項失敗（`AssertionError: Lists differ: [{'amount': 100}] != [] : the tool ran although the call was reported blocked`、`AssertionError: 1 != 0`、`AssertionError: Lists differ: [{'amount': 5}] != []`、`AssertionError: AgentControlBlocked not raised`）。確認在未修復前，未綁定 `post_tool_call` 時工具確實被執行且佔用 slot，缺陷在 Windows 環境確實重現。
2. **移植修正**：
   - 移植 PR #4428（commit `919e9262`）的實作與文件：
     - `policy-engine/sdk/python/agent_control_specification/_orchestration.py`：在 enforce 模式下，`run_tool` 於 pre-check 通過後先檢查 manifest 是否綁定 `post_tool_call`（支援 `extends` 繼承鏈），若未綁定則在呼叫工具前直接拋出 `AgentControlBlocked(InterventionPoint.POST_TOOL_CALL, ...)` 並釋放 tool call 預留 slot。
     - `policy-engine/sdk/python/agent_control_specification/_types.py`：更新 `AgentControlBlocked` 文件註解，說明 `run_tool` 在未綁定 `post_tool_call` 時提前拒絕的例外行為。
     - 文件同步：`docs/tutorials/55-agent-control-specification.md`、`policy-engine/QUICKSTART.md`、`policy-engine/README.md`、`policy-engine/sdk/python/README.md`。
3. **驗證結果**：
   - `pytest tests/test_run_tool_unbound_post.py -v`：13 passed in 0.46s，全數通過。證明未綁定 `post_tool_call` 時工具 callable 不被調用（`tool.calls == []`）。
   - `pytest tests/test_orchestration.py -v`：12 passed in 0.26s，既有編排測試全數維持通過。
   - `pytest tests -q --tb=short`（全套 360 測試）：312 passed、42 skipped、6 failed（6 failed 均為缺少外部 `opa.exe` 依賴，與 2026-10-30 基準完全一致）。
   - 本機閘門 `pwsh -NoProfile -File tools\dev_check.ps1`：全數綠燈（exit 0）。

**裁決**：
- 採用上游 PR #4428（commit `919e9262` head）之修正、測試與文件更新。
- 路線圖「近期：可以直接動手」表格中相應項目完成並移除。
- 上游 CHANGELOG 條目照慣例不套。
- 這是與上游分歧的產品碼：上游合併或改寫此修正時，以上游版本為準。
- 測試需要 `_native`；`tools/dev_check.ps1` 不裝產品套件，`fork-product-windows.yml` 也沒有 policy Python SDK job，所以目前只有本機跑過，沒有 CI 守著（路線圖中期已列）。

## 2026-11-02：上游審查第六輪（9bfdd5f4 → d1d0ccea）

**範圍**：9 個 commit、PR #4468–#4492 共 23 個（`--state all`：8 已合併、14 open、1 已關閉未合併；#4481、#4485 是 issue）。已合併的 8 個中取上游版本 7 個（#4480 未取，見 WATCH）；open 的 14 個中移植 10 個（#4489 先移植後撤回）、採用 #4482、其餘 3 個（#4486、#4490、#4489）不在工作樹、issue #4481、#4485。水位：commit `9bfdd5f4` → `d1d0ccea`、PR 4467 → 4492、issue 4426 → 4485。

**方法**：上游這幾天的 9 個 commit 全是 agent-sre／agent-runtime／agent-rag-governance 的缺陷修正與一個範例政策修正，沒有依賴升版。已合併的 PR 以「工作樹與 `upstream/main` 逐位元組相同」確認；仍 open 的 PR 依判準八取目前 head，移植程式與測試（CHANGELOG 不動），每筆由前一位 worker 先確認新測試在舊碼失敗、移植後通過，本輪收尾時再跑一次聚焦測試。採用後逐套件跑聚焦測試：agent-discovery `test_reconciler` 9、agent-hypervisor `test_observability` 31、agent-lightning `test_lightning_comprehensive` 108、agent-mesh `test_trust_policy` 37、agent-os `test_retry` 21、agent-rag-governance 全套 146、agent-runtime `test_deploy` 74、agent-sre 的 blue_green 23／chaos_scheduler 38／cost_optimizer 22／k8s 47／mcp_server 22／runbooks 35／incidents 20、a2a-protocol 52，全數通過。

### 採用：已合併的上游 commit（取上游版本）

| 項目 | 結論 | 證據 | 重看條件 |
| --- | --- | --- | --- |
| commit `ea12b73`（#4468，chaos 停機窗結束分鐘封鎖到最後一秒） | 採用（取上游版本） | `agent_sre/chaos/scheduler.py` 與 `tests/test_chaos_scheduler.py` 和 `upstream/main` 的 `git diff` 為空；新測試在舊碼失敗 | — |
| commit `1b68053`（#4469，`CostOptimizer.recommend` 成本相同時選品質較高者） | 採用（取上游版本） | `cost/optimizer.py`、`tests/test_cost_optimizer.py` 與 `upstream/main` 差異為空；舊碼失敗、新碼 22 passed | — |
| commit `e925024`（#4470，blue-green 驗證在逾時時停止） | 採用（取上游版本） | `delivery/blue_green.py`、`tests/test_blue_green.py` 與 `upstream/main` 差異為空；23 passed | — |
| commit `7ee2acc`（#4473，chaos 停機時間無法解析時拒絕） | 採用（取上游版本） | 與 #4468 同檔，`scheduler.py` 差異為空；38 passed | — |
| commit `e14fe19`（#4474，`DockerDeployer.logs` 含 agent 的 stderr） | 採用（取上游版本） | `agent_runtime/deploy.py`、`tests/test_deploy.py` 差異為空；74 passed | — |
| commit `6d2a138`（#4475，被拒的 collection 以查詢雜湊稽核） | 採用（取上游版本） | `agent_rag_governance/governor.py`、`tests/test_governor.py` 差異為空；rag 全套 146 passed | — |
| commit `95cd5f2`（#4476，AgentRollout CRD 保留步驟的 analysis criteria） | 採用（取上游版本，其上疊加 #4483） | `helm/README.md` 與 `upstream/main` 差異為空；`crd.yaml`、`k8s/__init__.py` 只差 #4483（open）加的 4 行與 9 行 | 上游合併 #4483 |
| commit `4eca1f5`（#4461，GitOps 規格寫 CRD 欄位名） | 已存在 | 上一輪以 open PR 移植；`delivery/gitops.py`、`tests/unit/test_p2_features.py` 與 `upstream/main` 差異為空 | — |

### 採用：仍 open 的上游 PR（移植程式與測試，CHANGELOG 不動；上游合併同一修正時以上游版本為準）

| 項目 | 結論 | 證據與理由 | 重看條件 |
| --- | --- | --- | --- |
| PR #4472（agent-sre 把相關訊號合成一個 incident；head `8000fc71`） | 採用（移植） | `incidents/detector.py` +50，`tests/unit/test_incidents.py` +80；舊碼失敗、移植後 20 passed。規格 `docs/specs/AGENT-SRE-GOVERNANCE-1.0.md` 補 5 行訊號歸併說明 | 上游合併或改寫 |
| PR #4477（agent-discovery 把 reconciliation 狀態與掃描風險標籤存回 inventory；head `37e5badc`） | 部分採用 | 只移植 `reconciler.py`（+3）與 `tests/test_reconciler.py`（+21），9 passed。PR 另改的 CLI／inventory 儲存部分不移植：fork 已有自己的 CLI 與 `inventory.save()` | 上游合併，且 fork 的 CLI 路徑需對齊 |
| PR #4478（runbook rollback 失敗時回報失敗而不是 `rolled_back`；head `ff0e756a`） | 採用（移植；3447f79e 漏收 `.cspell-repo-terms.txt` 的 `runbook`，2026-11-08 事後稽核發現並補上） | `incidents/runbook_executor.py` +18；`tests/test_runbooks.py` +42，35 passed | 同上 |
| PR #4479（MCP 成本工具拒絕負值與非有限數；head `9c198982`） | 採用（移植） | `mcp/server.py` +19；`tests/test_mcp_server.py` +36，22 passed；`docs/specs/MCP-SECURITY-GATEWAY-1.0.md` 補輸入驗證說明 | 同上 |
| PR #4483（AgentRollout status 符合 CRD schema；head `c42730a4`） | 採用（移植） | `k8s/__init__.py`、`templates/crd.yaml`、`tests/test_k8s.py` +51；47 passed | 同上 |
| PR #4484（拒絕負的 `max_retrievals_per_minute`；head `d843a2d6`） | 採用（移植） | `agent_rag_governance/policy.py` +10，`tests/test_policy.py` +16；rag 全套 146 passed | 同上 |
| PR #4487（`emit_to_store` 只計 store 接受的 span；head `d54e0d73`） | 採用（移植） | `agent_lightning_gov/emitter.py` +11，測試 +16；lightning 108 passed | 同上 |
| PR #4488（`TaskEnvelope.fail` 被拒時保留任務的錯誤；head `5fa782fa`） | 採用（移植） | `a2a_agentmesh/task.py` +8，`tests/test_a2a.py` +18；52 passed | 同上 |
| PR #4491（事件查詢 `limit=0` 回傳空陣列；head `4c11e876`） | 採用（移植） | `observability/event_bus.py` +11、`api/server.py` 1 行；`tests/unit/test_observability.py` +35，31 passed | 同上 |
| PR #4492（`retry` 拒絕 `max_attempts` < 1 與負的 backoff；head `27c6928d`） | 採用（移植） | `agent_os/retry.py` +12，`tests/test_retry.py` +45；21 passed | 同上 |
| PR #4482（agent-os 文件的 9 個相對連結；open，head `bbb2482e`） | 採用 | 只改 3 份 Markdown。fork 現況 `agent-os/docs/index.md:138-141,162`、`tutorials/copilot-governance.md:274-276` 的連結指向不存在的路徑（例如 `agent-os/docs/extensions/jetbrains/`、`agent-os/CONTRIBUTING.md`，兩者 `ls` 皆不存在），PR 改後的目標（`extensions/{jetbrains,cursor,copilot}`、`agent-governance-typescript/agent-os-vscode`、根 `CONTRIBUTING.md`、`docs/{policy-schema,kernel-internals,security-spec}.md`、`agent-os/examples/carbon-auditor`）逐一 `ls` 確認存在；套用後用腳本解析三份檔的相對連結，只剩 `index.md` 的 `../notebooks/04-verification.ipynb` 不存在（PR 沒碰，上游同樣壞） | 上游合併 |

### 不採用或 WATCH

| 項目 | 結論 | 證據與理由 | 重看條件 |
| --- | --- | --- | --- |
| commit `d1d0cce`（#4480，india cert-in／sebi Rego 政策對每個 evaluation 都 deny；已合併，head `330a8205`） | WATCH（adoption pending，本機無法驗證） | 修正改 `examples/policies/india-regulatory/rego/` 的 2 個政策與 3 個測試（+181/-2）。本機沒有 `opa`（`which opa` 無輸出），fork 也沒有任何 workflow 跑 `opa test`（`git grep 'opa test' -- .github tools` 無命中），無法證明舊碼失敗、新碼通過；不為此下載二進位檔。先移植過再還原，工作樹不含此檔 | 本機或 CI 取得 `opa`，再整批取上游版本並跑 `opa test examples/policies` |
| PR #4486（cmvk 保留 HTTP 狀態與伺服器錯誤細節；open，head `9d20e027`，Fixes #4485） | WATCH（adoption pending，本機無法驗證） | TypeScript 修正（+24/-2），改 `cmvkClient.ts`。本機沒有可跑該套件 TypeScript 測試的環境，先移植再還原 | 本機能跑 `agent-os-vscode` 與 cursor 擴充的 TypeScript 測試；上游合併 |
| PR #4471（Functions 編輯器設定；`.vscode/*`、`.gitignore`、`.funcignore`；已關閉未合併，head `8097f039`） | 不收 | 已關閉未合併。內容只是把個人編輯器設定納入版本控制，並改 `.gitignore` 的 `.vscode/` 排除（fork `.gitignore:28` 目前排除，`.vscode/` 在 fork 不存在）；與 fork 的產品行為無關，且改 `.gitignore` 會讓個人編輯器檔案進版控 | — |
| PR #4489（trust-policy `matches` 允許有界量詞 regex；open，head `fb6c882b`） | WATCH（不採用，已撤回移植） | 上游審查者給 CHANGES_REQUESTED：放行 `{` 會重開 ReDoS。審查者實測 `^(a{1,10}){1,10}$` 通過移植後的檢查，32 字元輸入 4.38 s、34 字元 13.33 s；移植前的程式碼（拒絕 `{`）會直接擋下。已把 `trust_policy.py` 與 `tests/test_trust_policy.py` 還原為移植前版本，並新增 `test_matches_rejects_nested_bounded_quantifier_redos` 釘住該 pattern 必須被拒。代價：`^svc-[0-9]{4}$` 這類單層有界量詞仍被擋（fail-closed），PR 想修的問題在 fork 仍存在 | 上游以不重開 ReDoS 的方式合併（例如逐項檢查巢狀量詞）；已列入 `monitored` |
| PR #4490（CI：在 policy-validation 跑範例 Rego 測試；open，head `6b4a17d9`，Fixes #4481） | 不採用 | 只改 `.github/workflows/policy-validation.yml`（`.github/` 變更需另做安全審查，見 `AGENTS.md` 路由規則 4）。fork 的 `policy-validation.yml` 每個 job 都閘在 `github.repository == 'microsoft/agent-governance-toolkit'`（第 14、35、109 行），fork 不會執行新 job；新 job 要在 runner 下載 OPA 1.22.0，且在 runner 下載外部二進位檔屬 CI 架構變更，本輪不為此開例外 | fork 要在自己的 CI 驗收範例 Rego 時，改以 fork 自己的 workflow 設計 |
| issue #4481（264 個範例 Rego 測試從未在 CI 執行） | WATCH | 屬上游 CI 覆蓋缺口，不是產品缺陷；修正 PR #4490 已不採用。#4480 的 Rego 修正是這個缺口造成的實例，兩者一起重看 | 本機或 CI 能跑 `opa test`（同 #4480） |
| issue #4485（CMVK client 丟掉非 401／429 的 HTTP 錯誤細節） | WATCH（對應 PR #4486 pending） | 缺陷描述成立於 fork（`cmvkClient.ts` 以 `error.message` 重新拋出，同 issue 所述）；修正是 PR #4486，本機無 TypeScript 測試環境，見上 | 同 PR #4486 |

### 順帶記錄

- 工作樹的 `docs/fork` 以外變更都來自上述採用項目；沒有動 `tools/check_upstream_updates.py`。
- #4480、#4486 兩項的驗證條件已列入 `ROADMAP.md` 中期表。
- 計數更正：本輪取上游版本的已合併 PR 為 7 個（#4468、#4469、#4470、#4473、#4474、#4475、#4476；#4480 未取）；移植的 open PR 為 10 個（#4472、#4477 部分、#4478、#4479、#4483、#4484、#4487、#4488、#4491、#4492），另採用 #4482；#4489 撤回。先前寫的「13 個」含 #4489，且「8 個已合併」含未取的 #4480。
- `tools/upstream_baseline.json` 新增 `monitored`，把 14 個 open PR 的 head 與狀態釘住，上游改動 head 或合併／關閉時 `check_upstream_updates.py` 會報出。

## 2026-11-04：修補 Dependabot 告警 #298/#299；取代 PR #57（其 lockfile 刪掉 hono-openapi（@mastra/core 的相依）的 peer 條目，PR CI 因此失敗）

**成因**：GitHub 於 2026-10-28 發佈 `@hono/node-server` 安全公告 GHSA-rmxm-3fg6-px4f（CVE-2026-118663，medium，影響 `>= 1.19.10, < 2.1.3`，首個修補版 2.1.3）。GitHub 於 2026-11-04 在 fork 開立告警 #298（`policy-engine/sdk/node`）與 #299（`agentmesh-integrations/mastra-agentmesh`），Dependabot 自動開啟 PR #57。`main` 分支最新的 Fork product Windows workflow（commit `938ccb42`，run 41477235564）維持綠燈；紅燈發生在 PR #57 分支的 PR CI（run 41891134325）。Dependabot 的 lockfile 演算法更新時移除了 `@mastra/core` 所依賴的 `hono-openapi` 1.3.0 宣告的 peerDependencies（`@standard-community/standard-json`、`@types/json-schema` 等），導致 Windows runner 執行 `npm ci --ignore-scripts` 時拋出 `npm error code EUSAGE` 錯誤紅燈。

**做法**（依 2026-10-24 與 2026-10-28 處理依賴安全告警的慣例）：
- `@hono/node-server` 1.19.17 → 2.1.3：最新版 2.1.6 於 2026-11-02 發佈，未滿 7 天冷卻期；依 2026-10-28 先例釘首個修補版 2.1.3（發佈於 2026-09-29，已超過 35 天）。1.x 無已修補版本（1.19.18 仍在受影響範圍）。`mastra-agentmesh` 與 `policy-engine/sdk/node` 兩處的 `package.json` 在 `overrides` 中新增精確釘版 `"@hono/node-server": "2.1.3"`。不採用 PR #57 損壞的 lockfile，改由 `npm install --package-lock-only --ignore-scripts` 重生乾淨 lockfile，僅精確更新 `@hono/node-server` 條目，完整保留既有 peerDependencies 與相依結構。
- 回歸測試：在 `tools/tests/test_fork_product_windows.py` 新增 `test_hono_node_server_advisory_remediation_and_lock_integrity`，斷言兩套件的 `overrides` 均存在、lockfile 的 `@hono/node-server` 版本 >= 2.1.3 且與 override 相等，並斷言 `mastra-agentmesh` 保留 `@standard-community/standard-json`。在未修復的乾淨 HEAD 上執行該測試呈現先紅（Missing @hono/node-server override），套用修復後呈現後綠。
- 驗證：
  1. `agentmesh-integrations/mastra-agentmesh` 跑 `npm ci --ignore-scripts` exit 0；`npm run patch:dependencies && node scripts/patch-provider-utils.mjs --check` 通過；`npm run build` 通過；`npm run lint` 通過；`npm test` 31 passed。
  2. `policy-engine/sdk/node` 跑 `npm ci --ignore-scripts` exit 0。
  3. 全套本機 gate `pwsh -NoProfile -File tools\dev_check.ps1` exit 0。
  4. `python -m pytest tools/tests/test_fork_product_windows.py` 15 passed。

## 2026-11-07：修補 Dependabot 告警 #305/#315（minimatch）；兩個 Dependabot 安全更新 job 因 `update_not_possible` 失敗

**成因**：GitHub 於 2026-10-30 發佈 minimatch 公告 GHSA-g3hv-75wg-m249（CVE-2026-118764，medium，影響 `>= 7.0.0, < 11.0.1`，首個修補版 11.0.1），於 2026-11-07 在 fork 開立告警 #305（`agent-os/extensions/mcp-server`）與 #315（`agent-governance-typescript`；#303 在 `extensions/copilot`，本輪未處理）。兩個 Dependabot 安全更新 job（run 42364114916、42364114656，commit `42e75556`）都以 `update_not_possible` 失敗：log 寫明修補版存在，但唯一的解法路徑會把 `@typescript-eslint/eslint-plugin` 從 8.70.1 降到 7.0.0，因為 `eslint` 10.11.0、`@eslint/config-array` 0.23.5、`@typescript-eslint/typescript-estree` 8.70.1 都宣告 `minimatch ^10.2.x`，不接受 11.x。Dependabot 能做的最高版本是 10.2.5（mcp-server）與 9.0.9（typescript，lock 內 `glob` 的巢狀副本），兩者都在受影響範圍內。

**歸屬判斷**：兩個 `package.json` 本來就帶有 fork 維護的 `overrides`（`@modelcontextprotocol/sdk`、`proxy-addr` 等），且 2026-11-04 hono 處理已有 fork 以 overrides 修依賴告警的先例，所以由本 fork 直接處理，不等上游。

**做法**（依 2026-10-28、2026-11-04 慣例）：
- minimatch 釘 11.0.1（發佈於 2026-10-27T22:26:03Z，11 天），滿足 7 天冷卻；11.0.4（11-02）、11.0.5（11-05）未滿，依先例取首個修補版。7.x–10.x 無修補版。minimatch 11.0.1 新增相依 `@isaacs/nonrecursive-glob-match ^1.0.1`，其最新版 1.1.0 發佈於 2026-11-05T21:38:25Z（未滿 7 天），兩套件的 `overrides` 改釘 1.0.3（2026-10-28T19:50:48Z，10 天）。
- `mcp-server` 沒有 minimatch 3.x 的使用者，`overrides` 用全域 `"minimatch": "11.0.1"`。`agent-governance-typescript` 先試過全域釘版，結果 `jest --coverage` 壞掉：minimatch 11 的 CommonJS 匯出從函式變成物件，`test-exclude` 6.0.0 與其巢狀 `glob` 7.2.3 以 3.x 風格 `require('minimatch')(...)` 呼叫，丟 `TypeError: minimatch is not a function`（`is-outside-dir-win32.js`）。改為只動有漏洞的使用者：`"minimatch@^10": "11.0.1"`（eslint 系）與 `"glob@^10": { "minimatch": "11.0.1" }`（glob 10.5.0 要求 `^9.0.4`）。`"minimatch@^9"` 這種範圍鍵在增量更新 lock 時動不了巢狀的 9.0.9，所以改用巢狀形式，並先從 lock 移除 `glob/node_modules` 下過期的 minimatch／brace-expansion／balanced-match 條目再重生。`test-exclude` 的 minimatch 3.1.5（含 brace-expansion 1.1.21、balanced-match 1.0.2、concat-map）不在公告範圍（`>= 7.0.0`），刻意保留。
- 以 `npm install --package-lock-only --ignore-scripts` 重生 lockfile。`mcp-server` 只動 `minimatch` 10.2.5 → 11.0.1 並新增 `@isaacs/nonrecursive-glob-match` 1.0.3；typescript 另移除 `glob/node_modules` 下的 minimatch 9.0.9、brace-expansion 2.1.7、balanced-match 1.0.2。
- 回歸測試：`tools/tests/test_fork_product_windows.py::test_minimatch_advisory_remediation_leaves_no_vulnerable_lock_entry`，斷言 lock 內無 `>= 7.0.0, < 11.0.1` 的 minimatch 條目、根層為 11.0.1、`nonrecursive-glob-match` 為 1.0.3、`test-exclude` 的 minimatch 仍 < 7；乾淨 HEAD 上紅。
- 稽核文件：`docs/dependency-audits/2026-11-07-minimatch-advisory.md`。
- 驗證：typescript SDK `npm ci --ignore-scripts`、`npm run build`、`npm run lint`、`npm test`（43 suites、712 tests）、`jest --coverage` 冒煙（`tests/audit.test.ts`，17 passed）皆 exit 0；mcp-server `npm ci --ignore-scripts`、build、lint、`npm test` 皆 exit 0（該套件沒有測試檔，也沒有 Fork product Windows job）。`npm ls minimatch`：mcp-server 全為 11.0.1；typescript 除 `test-exclude` 與其 `glob` 7.2.3 的 3.1.5 外全為 11.0.1。
- 未處理：#303（copilot extension 的同一公告）與 #304（mcp-server 的 `@hono/node-server`）仍開著。

## 2026-11-07：修補 Dependabot 告警 #303（copilot extension 的 minimatch）與 #304（mcp-server 的 @hono/node-server）

**成因**：與同日 #305／#315 同一批。#303 是 minimatch GHSA-g3hv-75wg-m249（影響 `>= 7.0.0, < 11.0.1`，首個修補版 11.0.1），#304 是 `@hono/node-server` GHSA-rmxm-3fg6-px4f（CVE-2026-118663，影響 `>= 1.19.10, < 2.1.3`，首個修補版 2.1.3，公告發佈於 2026-10-28T21:05:00Z）；兩者都在 2026-11-07T10:28:37Z 開立。mcp-server 的 lock 當時是 `@hono/node-server` 2.1.1。

**做法**（沿用同日 minimatch 條目與 2026-11-04 hono 條目）：
- #303：`extensions/copilot` 的 `overrides` 新增 `"minimatch@^10": "11.0.1"`、`"glob@^10": { "minimatch": "11.0.1" }`、`"@isaacs/nonrecursive-glob-match": "1.0.3"`（與 `agent-governance-typescript` 相同的範圍型寫法）。該套件同樣有 `test-exclude` 6.0.0 與其 `glob` 7.2.3 以函式形式呼叫 `require('minimatch')`，minimatch 11 的物件匯出會讓 `jest --coverage` 噴 `minimatch is not a function`，所以它們的 3.1.5（含 brace-expansion 1.1.21、balanced-match 1.0.2、concat-map）刻意保留。lock 重生前先移除過期的 `glob/node_modules/{minimatch,brace-expansion,balanced-match}` 條目；第一次重生時 npm 把 11.0.1 分散放進各使用者底下而沒有提升到根層，所以連同這些中間條目一併移除後再重生，最終 lock 根層只有一份 minimatch 11.0.1（copilot lock 異動 12 增 37 刪）。
- #304：`extensions/mcp-server` 的 `overrides` 新增精確釘版 `"@hono/node-server": "2.1.3"`（發佈於 2026-09-29T06:10:34Z，39 天；2.1.6 於 11-02 發佈未滿 7 天，依先例取首個修補版）。唯一使用者是 `@modelcontextprotocol/sdk@1.32.1`，其宣告 `"@hono/node-server": "^1.19.9 || ^2.0.5"`，2.1.3 在接受範圍內；lock 原本就是 2.x（2.1.1），屬同線小版本更新。2.x 要求 Node >= 20 而該套件 `engines` 為 `>=18.0.0`，與 2026-11-04 對 `policy-engine/sdk/node` 接受的差異相同。mcp-server lock 異動 3 增 3 刪（只動 `@hono/node-server` 版本／resolved／integrity）。
- 回歸測試：`test_minimatch_advisory_remediation_leaves_no_vulnerable_lock_entry` 納入 copilot（lock 內無 `>= 7.0.0, < 11.0.1`、根層 11.0.1、`nonrecursive-glob-match` 1.0.3、兩個 jest 套件的 `test-exclude` minimatch 仍 < 7）；`test_hono_node_server_advisory_remediation_and_lock_integrity` 納入 mcp-server（override 存在、lock 版本 >= 2.1.3 且等於 override）。
- 稽核文件：`docs/dependency-audits/2026-11-07-copilot-minimatch-mcp-server-hono.md`。
- 驗證：copilot `npm ci --ignore-scripts`、`npm run build`、`npm run lint`、`npm test`（3 suites、17 tests）與 `jest --coverage` 冒煙（3 suites、17 tests）皆 exit 0，`npm audit` 不再列 minimatch；mcp-server `npm ci --ignore-scripts`、build、lint、`npm test` 皆 exit 0（沒有測試檔），`npm audit` 0 vulnerabilities。
- 處理後仍開著的告警與本輪無關：#300（mcp-proxy 的 `@hono/node-server`）、#301（copilot 的 follow-redirects）、#292／#286（deepmerge）、#306–#312（pypdf）、#316（cedar-policy）。

## 2026-11-07：清掉其餘開放的 Dependabot 告警（#300、#301、#306–#312、#316；#292／#286 維持延後）；mcp-server／mcp-proxy 的 engines 升到 Node 20

**成因**：同日 minimatch／hono 兩輪之後，開放告警剩 12 筆：#300（mcp-proxy 的 `@hono/node-server`，GHSA-rmxm-3fg6-px4f，首個修補版 2.1.3）、#301（copilot extension 的 follow-redirects，GHSA-mrwp-f3q8-3g9p，High，影響 `>= 1.16.0, <= 1.16.1`，首個修補版 1.16.2）、#306–#312（caas 的 pypdf，七則 High 公告，首個修補版 6.21.3 或 6.21.4，要 6.21.4 才全部清掉）、#316（policy-engine 的 cedar-policy，GHSA-c33x-vcv4-vg3g，Low，首個修補版 4.11.1）、#292／#286（deepmerge，GHSA-gcqx-w48m-w2h4，Low，無修補版）。每筆都先用 `gh api repos/SanHsien/agent-governance-toolkit/dependabot/alerts/<n>` 與 `gh api advisories/<ghsa>` 查實範圍與首個修補版，再用 npm／PyPI／crates.io 查每個新版本的發佈時間。

**歸屬判斷**：全部由本 fork 直接處理。mcp-proxy 沿用同日其他套件的 fork `overrides` 慣例；copilot 與 pypdf 分別是 lock 更新與一行精確釘版；cedar-policy 是 lock 內的間接相依（`agent_control_specification_core` 的 `cedar` feature 轉給 `agent-control-spec` 0.4.0-alpha.4，其 `cedar-policy ^4`），沒有任何 `Cargo.toml` 寫到它，只能動 lock。

| 告警 | 結論 | 證據 | 重看條件 |
| --- | --- | --- | --- |
| #300 `@hono/node-server`（mcp-proxy） | 修補：`overrides` 釘 `2.1.3`，lock 2.1.1 → 2.1.3（4 增 4 刪） | 2.1.3 發佈於 2026-09-29（39 天）；2.1.6（11-02）未滿冷卻期，依先例取首個修補版。唯一使用者是 `@modelcontextprotocol/sdk` 1.32.0，其範圍 `^1.19.9 \|\| ^2.0.5` 含 2.1.3。`src` 不引用 hono，import 冒煙通過 | 上游 SDK 範圍或 hono 公告變動 |
| #301 `follow-redirects`（copilot） | 修補：只更新 lock，1.16.1 → 1.16.2（3 增 3 刪），不加 override | 1.16.2 發佈於 2026-10-25（13 天），是最新版；axios 1.20.0 要 `^1.16.0`，範圍本來就含修補版；無相依、無新增套件 | — |
| #306–#312 `pypdf`（caas） | 修補：`requirements.txt` 6.21.2 → 6.21.4；`requirements.lock` 的 pypdf 區塊 6.7.5 → 6.21.4（換成 6.21.4 的 wheel／sdist sha256） | 6.21.4 發佈於 2026-10-28（10 天）；6.21.3 不夠（#310–#312 要 6.21.4）；7.0.0（2026-11-06，1 天）未滿冷卻期且超過 `pyproject.toml` 的 `<7.0` 上限。`requirements.lock` 是手維護、沒有 lock 工具產生、也沒有任何檔案引用，只換 pypdf 區塊以免擴大異動 | — |
| #316 `cedar-policy`（policy-engine） | 修補：`Cargo.lock` 的 cedar-policy／-core／-formatter 4.11.0 → 4.11.1（各 version＋checksum，共 6 增 6 刪）；`examples/coding_agent/app/Cargo.lock` 同樣鎖 4.11.0（Dependabot 沒報），一併修 | 4.11.1 發佈於 2026-06-09（151 天）；三個 crate 的相依清單與 4.11.0 相同，沒有新增套件。`agent-governance-rust` 與 benchmark 的 lock 已是 4.13.0，不動。不跳到 4.13.0／4.14.0：只需要首個修補版，且 4.14.1（11-02）未滿冷卻期 | 要把 policy-engine 與 agent-governance-rust 的 Cedar 版本對齊時另案處理 |
| #292／#286 `deepmerge` | 維持延後（2026-10-29 的裁決再確認，不改 lock、不 dismiss；**已被 2026-11-08 取代**，改為 dismiss，見「2026-11-08：deepmerge 告警 #292／#286 改為 dismiss」） | 公告仍無修補版；`npm view deepmerge` 最新仍是 4.3.1（2023-03-16）；`npm ls deepmerge` 在兩個套件都只有 `jest` → `@jest/core` → `jest-config` 一條路徑，lock 皆 `dev: true`。以別的套件做 override 替換等於把低風險、僅開發環境的告警換成未審的套件，不做 | 公告出現 first_patched_version；npm 出現 > 4.3.1 且滿 7 天的版本；或 jest-config 移除該相依。重看時用範圍型 override 只改 `jest-config` 這個使用者 |

**cedar lock 的做法**：`cargo update -p cedar-policy --precise 4.11.1` 除了三個 cedar crate，還把 8 條無關的 `windows-sys` 相依邊（errno、rustix、socket2、tempfile 等）從 0.61.2 改到 0.52.0／0.60.2，與告警無關且降級，所以丟棄該輸出，只手改 6 行（checksum 取自該次輸出），再用 `cargo metadata --locked` 驗證：兩個目錄都 exit 0，cargo 會拒絕需要改動的 lock 並核對下載 crate 的 checksum。

**engines 決定（mcp-server、mcp-proxy 升到 `>=20`）**：`@hono/node-server` 2.x 要 Node >= 20，而它是這兩個套件的 runtime 相依（經 MCP SDK）。SDK 範圍雖留 1.x 出口，但 1.x 沒有修補版（影響 `>= 1.19.10, < 2.1.3`），override 之後每次安裝都是 2.x。維持 `>=18.0.0` 等於宣稱支援套件實際跑不起來的 Node 版本（npm 只印 EBADENGINE 警告就裝）。Node 18 已於 2025-04 結束支援，CI 建這些套件都用 Node 20 或 22，lock 本來就解到 2.x，所以升級沒有實質成本。兩個 `package-lock.json` 根項目的 `engines` 一併重生。**沒動 `policy-engine/sdk/node`**（仍是 `>=18`）：2026-11-04 已接受那個差異，它是 napi 原生綁定、各平台套件另外發佈，要另外決定；已列入 ROADMAP 近期表。（**此項已被 2026-11-08 取代**：決定維持 `>=18`，見「2026-11-08：`policy-engine/sdk/node` 的 `engines.node` 維持 `>=18`」。）

**回歸測試**（`tools/tests/test_fork_product_windows.py`）：
- `test_hono_node_server_advisory_remediation_and_lock_integrity` 納入 mcp-proxy，並新增斷言：mcp-server 與 mcp-proxy 宣告的 `engines.node` 不低於 lock 內 hono 要求的版本，且與 lock 根項目一致。
- 新增 `test_follow_redirects_advisory_remediation_leaves_no_vulnerable_lock_entry`、`test_pypdf_advisory_remediation_pins_patched_release_in_every_caas_manifest`（`requirements.txt` 在 `[6.21.4, 7.0.0)`、`requirements.lock` 同版且有 wheel 與 sdist 兩個 hash、`pyproject.toml` 範圍仍含該版）、`test_cedar_policy_advisory_remediation_leaves_no_vulnerable_cargo_lock`（掃所有 git 追蹤的 `Cargo.lock`，不只 Dependabot 點名的那個，且三個 cedar crate 版本一致）、`test_deepmerge_unpatched_advisory_is_only_tolerated_with_a_dated_deferral`（仍有有漏洞的 deepmerge 時，必須 `dev: true`，且稽核文件與 10-29 條目都要保有日期與重看條件）。

**驗證**：
1. mcp-proxy：`npm ci --ignore-scripts`、`npm run build`、`npm test`（11 passed）、`npm audit`（0 vulnerabilities）皆 exit 0；`npm run lint` exit 2，原因是 `eslint src` 在 ESLint 8 沒有 `--ext .ts`，找不到任何檔案（file pattern 錯誤，與本輪的 override／engines 無關，未處理）。
2. copilot：`npm ci --ignore-scripts`、build、lint、`npm test`（3 suites、17 tests）與 `jest --coverage` 冒煙（同樣 17 passed）皆 exit 0；`npm audit` 不再列 follow-redirects，仍列 deepmerge（延後）與不相關項。
3. mcp-server：`npm ci --ignore-scripts`、build、lint、`npm test`（無測試檔）皆 exit 0，`npm audit` 0 vulnerabilities；mcp-proxy 與 mcp-server 的 hono／MCP SDK transport import 冒煙都印出 `transport function hono 2.1.3 function function`。
4. pypdf：拋棄式 venv 裝 6.21.4，`PdfWriter`／`PdfReader` 往返成功；caas `tests` 119 passed、18 failed，換成 6.21.2 同環境失敗的 18 項完全相同，所以非本輪造成（原因未查）。
5. policy-engine：`cargo test --locked --no-fail-fast -p agent_control_specification_core -p agent_control_specification` 除 `host::tests::from_path_zero_config_evaluates_rego_manifest` 外全過；該項在未改的 lock 上同樣失敗（Deny／Allow 斷言），走 Rego 路徑，本機沒有 `opa`，與 cedar 無關。
6. 稽核文件：`docs/dependency-audits/2026-11-07-npm-hono-follow-redirects-deepmerge.md`、`2026-11-07-caas-pypdf-6.21.4.md`、`2026-11-07-policy-engine-cedar-policy-4.11.1.md`。
- 處理後仍開著的告警只剩 #292／#286（deepmerge，上述延後）。Dependabot 告警要等 push 後 GitHub 重新掃描才會自動關閉，本輪沒有 dismiss 任何告警。

## 2026-11-08：更正 TypeScript SDK 的 minimatch override 寫法（CI 的 npm 10 不認範圍鍵）

**症狀**：`main` 上 `Fork product Windows` 的 `fork typescript SDK (Windows)` 紅燈（run 42371378694，之前的 42368203339、42367260399 同樣），`npm ci --ignore-scripts` 報 `EUSAGE`、`Missing: minimatch@10.2.6 from lock file`。其他 job（含 Copilot extension）綠。

**成因**：上一則把 `agent-governance-typescript` 寫成範圍鍵（`"minimatch@^10": "11.0.1"`、`"glob@^10": {...}`），在本機 npm 11.20.0（Node 26）下解析正確，我只在本機 npm 驗過。CI 用 Node 22.23.4／npm 10.9.9（setup-node log 的 `node: v22.23.4`、`npm: 10.9.9`）。用 `npx npm@10.9.9 ci --ignore-scripts` 在本機重現同樣錯誤；以 npm 10.9.9 重新解析時，`rimraf` 6.1.3 巢狀的 `glob` 13 會落在 minimatch 10.2.6（仍在受影響範圍內），與 npm 11 產出的 lock 不一致。範圍鍵在 npm 10 不會套用到每個巢狀使用者。

**做法**：`agent-governance-typescript/package.json` 改為全域 `"minimatch": "11.0.1"` 加明確豁免 `"test-exclude": { "minimatch": "3.1.5", "glob": { "minimatch": "3.1.5" } }`（移除範圍鍵），`@isaacs/nonrecursive-glob-match` 仍釘 1.0.3。這組寫法在 npm 10.9.9 與 11.20.0 下都解析成「根層 11.0.1 ＋ `test-exclude` 巢狀 3.1.5」，所以 lockfile 一個字都不用改；`npm ci` 在兩個版本都過，`jest --coverage` 仍可跑。不要用 npm 10 重生 lock：它會刪掉 npm 11 寫入的 `libc` 欄位（18 行）。回歸測試補上：TypeScript SDK 的 override 必須是全域 11.0.1 加 `test-exclude` 3.1.5 豁免。copilot extension 與 mcp-server 用 `npx npm@10.9.9 ci --ignore-scripts --dry-run` 驗過，皆 exit 0，維持原寫法。

**教訓**：本機 npm 比 CI（Node 22 內建 npm 10.9.x）新；動 `overrides` 或 lockfile 後，除了本機也要用 `npx npm@10.9.9 ci --ignore-scripts` 驗一次。

## 2026-11-08：`policy-engine/sdk/node` 的 `engines.node` 維持 `>=18`

**決定**：不升級，維持 `>=18`（維護者授權艦隊規劃長裁決）。

**證據**（2026-11-08 查本機 `main`）：`package.json` 沒有 `dependencies` 欄，只有 `devDependencies` 與可選 `peerDependencies`；lock 內 `node_modules/@hono/node-server` 2.1.3 標 `dev: true`、`optional: true`，不會隨已發佈的套件安裝，所以它的 Node >= 20 要求不構成對使用者的承諾。十個平台套件（`npm/*/package.json`）沒有宣告 `engines`。`policy-engine-ci.yml` 以 Node 20、`fork-product-windows.yml` 以 Node 22 建置與測試，沒有 Node 18 的 job。這和 mcp-server／mcp-proxy 不同：那兩個套件的 hono 是 runtime 相依，所以 2026-11-07 已升到 `>=20`。

**理由**：napi 原生綁定走 N-API，`>=18` 沒有被任何已發現的相依打破；升到 `>=20` 會無謂地讓仍在 Node 18 的使用者收到 EBADENGINE，卻沒有修任何實際問題。

**重新考慮的條件**：hono（或任何 Node >= 20 的套件）進入 `policy-engine/sdk/node` 的 runtime `dependencies`，或平台套件開始宣告 `engines`。

**測試**：`test_hono_node_server_advisory_remediation_and_lock_integrity` 新增斷言：只要 hono 不再是 dev/optional 或 package.json 出現 `dependencies`，`engines.node` 就必須不低於 hono 要求；且 lock 根項目 `engines` 與 package.json 一致。

## 2026-11-08：deepmerge 告警 #292／#286 改為 dismiss（tolerable_risk），不再維持開啟

**決定**：兩筆 deepmerge 告警（GHSA-gcqx-w48m-w2h4，low）以 `tolerable_risk` dismiss。維護者規則：不需要一直開著的告警就關掉。

**證據**（2026-11-08 `gh api repos/SanHsien/agent-governance-toolkit/dependabot/alerts/292`）：`first_patched_version` 為 null、scope 為 `development`、影響範圍 `>= 4.2.0, <= 4.3.1`；2026-10-29 重查已確認唯一路徑是 `jest` → `@jest/core` → `jest-config` → `deepmerge@4.3.1`，`--omit=dev` 為空，`src/` 無引用（見上方「2026-10-29：deepmerge 延後項目重查」）。

**理由**：沒有可安裝的修補版，開著不會觸發任何動作；以別的套件 override 替換 API 反而引入未驗證風險。

**重新考慮的條件**：deepmerge 發佈修補版、jest-config 移除該相依、或 deepmerge 進入 runtime 依賴。已 dismiss 的告警不會因公告補上修補版而自動重開，所以每週上游審查時重看 GHSA-gcqx-w48m-w2h4 是否出現 first_patched_version、或 deepmerge 是否進入 runtime 依賴。

## 2026-11-10：上游審查第七輪（d1d0ccea → 48f04e5a）

**範圍**：31 個 commit（`d1d0ccea..48f04e5a`）、PR #4493–#4540 共 45 個（`gh pr view` 逐號查：22 已合併、23 open；#4526 不存在）、issue #4527、#4528。水位：commit `d1d0ccea` → `48f04e5a`、PR 4492 → 4540、issue 4485 → 4528。

**方法**：31 個 commit 中 9 個是產品修正（#4059、#4477、#4478、#4483、#4484、#4487、#4488、#4491、#4492，全是水位以前就存在的 PR），22 個是 Dependabot 依賴升版（PR #4493、#4495–#4511、#4514–#4516、#4519）。產品修正先用 `git diff HEAD upstream/main -- <該 commit 的非 CHANGELOG 檔>` 量分歧：#4478、#4483、#4484、#4487、#4488、#4491、#4492 的差異為空（上一輪以 open PR 移植的內容與合併版逐位元組相同；#4478 那一檔 `.cspell-repo-terms.txt` 唯一的差異是 `vapt`，屬 #4480，見下）。45 個 PR 中已合併的 22 個全是依賴升版；23 個 open 的 PR 每一個都用 `gh pr diff` 取目前 head 的 diff：採用與判斷依據所在的 PR（#4512、#4513、#4521–#4524、#4530–#4540）讀完程式與測試，4 個 Dependabot PR（#4494、#4517、#4518、#4520）讀變更行，#4525、#4529 讀檔案清單、PR 本文與審查意見。這些 diff 存下後全部掃描過（長空白、`eval`／`new Function(`／`globalThis`／`child_process`／`curl |`、長 base64／hex、零寬與雙向控制字元、超過 300 字元的非 CHANGELOG 行）：沒有夾帶內容，只有三處命中，是 #4517、#4520 的 npm integrity 雜湊與 #4490 的 OPA sha256。

open PR 的採用規則：fork 存在同一缺陷、新測試在 fork 現碼失敗（先紅）、套用後通過（後綠），CHANGELOG 不動（沿用前幾輪）。上游審查者的 CHANGES_REQUESTED 若只涉及 PR 範本、CLA、CHANGELOG 或拼字，而審查者自己跑過程式與測試並認可程式正確，不當作程式問題；若涉及行為取捨或安全性（#4489、#4529）則不移植。先紅後綠是先只套測試檔取得紅、再套來源檔取得綠，指令為 `pytest <新測試檔>`，環境為 `PYTHONPATH=src`，`sqlglot`、`pytest-asyncio` 裝在暫存目錄，HOME 與 USERPROFILE 指到暫存目錄。

### 採用：已合併的上游 commit

| 項目 | 結論 | 證據 | 重看條件 |
| --- | --- | --- | --- |
| commit `0895688`（#4477，agent-discovery 把 reconciliation 狀態與掃描風險標籤存回 inventory；已合併） | 採用（取上游合併版） | 上一輪只移植了 `reconciler.py`。`git diff HEAD upstream/main` 在 `agent-discovery` 顯示三個檔不同：`cli/main.py`（fork 的 `reconcile` 在 `reconciler.reconcile()` 之後多呼叫 `inv.save()`）、`inventory.py`（`save()` 的位置與 docstring）、`tests/test_cli.py`（兩個測試取代一個）。三個檔取上游版：套用前 `pytest tests` 90 passed，套用後 91 passed。fork 在 `scanners/config.py` 與 `tests/test_scanners.py` 另有自己的分歧（路徑以 `as_posix()` 輸出），不動 | — |
| commits `9c6907a`、`a918f76`、`ade4d5a`、`ea260c5`、`abaf404`、`fa310ff`、`48f04e5`（#4478、#4483、#4484、#4487、#4488、#4491、#4492） | 已存在 | 上一輪以 open PR 移植，合併後的檔案與 `upstream/main` 逐位元組相同（上述 `git diff` 為空）。這七項（連同 #4477）從 `monitored` 移除 | — |

### 採用：仍 open 的上游 PR（移植程式與測試，CHANGELOG 不動；上游合併同一修正時以上游版本為準）

| 項目（head） | 結論 | 先紅後綠與證據 | 重看條件 |
| --- | --- | --- | --- |
| PR #4538（`ResponseLatency` 拒絕 0.0–1.0 以外的 percentile；`93c50e00`） | 採用（移植） | 傳入 `95` 會被夾成最大值。`tests/unit/test_indicators.py`：舊碼 6 failed、33 passed；套用後 39 passed | 上游合併 |
| PR #4539（burn-rate 視窗必須為正；`0689cbd4`） | 採用（移植） | `slo/objectives.py` 視窗為 0 時 `window_seconds or 3600` 靜默改量 1 小時，負值則永遠不觸發。`tests/unit/test_objectives.py`：舊碼 6 failed、29 passed；套用後 35 passed | 同上 |
| PR #4512（`SLOSpec.to_yaml` 保留未設定欄位以維持繼承；`075f65d8`，審查者確認程式正確，要求補 PR 範本與 CLA） | 採用（移植） | `to_yaml` 把子規格展開成預設值，讀回後蓋掉父規格。`tests/test_slo_spec.py`：舊碼 1 failed、29 passed；套用後 30 passed | 同上 |
| PR #4513（`ReplayEngine.diff` 比對每一個重名 span；`6f682bb1`，審查者要求補 CHANGELOG 與範本） | 採用（移植） | 舊碼以名稱建字典，只比最後一個。`tests/unit/test_engine.py`：舊碼 3 failed、16 passed；套用後 19 passed | 同上 |
| PR #4521（rag-governance 速率限制在鎖內取時間；`2945c018`，審查者重現競態，要求補範本） | 採用（移植） | `rate_limiter.py` 在取得鎖之前讀時鐘，延遲的執行緒會把過期時間戳排在新時間戳之後。`tests/test_rate_limiter.py`：舊碼 1 failed、7 passed；套用後 8 passed | 同上 |
| PR #4522（marketplace 安裝時強制依賴版本約束；`de7a6076`，審查者認可程式，另提 `_parse_dependency` 無呼叫端與 `match` 拼字問題，見右欄） | 採用（移植；測試的 `match="satisf"` 在 fork 改為完整訊息片段） | 上游審查者另指出兩點：`installer.py` 的 `_parse_dependency` 已無呼叫端、只剩 `tests/test_parse_dependency.py` 使用；測試的 `match="satisf"` 會被 cspell 擋。fork 的處理：`_parse_dependency` 保留不刪（刪它要連帶刪既有測試，擴大與上游的分歧，且上游尚未決定），待上游處理；`match` 改為 `"No version of dep"` 與 `"Installed dependency dep@3.0.0"`（對應 `registry.py` 與 `installer.py` 實際訊息），`test_dependency_ranges.py` 與 `test_parse_dependency.py` 18 passed。舊碼的 `_parse_dependency` 只留 `==`，其餘約束丟掉，且已安裝的依賴不檢查版本。`tests/test_dependency_ranges.py`：舊碼 5 failed、4 passed；套用後 9 passed | 同上 |
| PR #4523（marketplace artifact 升級失敗時保留已安裝外掛；`df09e682`，審查者認可，要求補範本） | 採用（移植） | 改為在 `plugins_dir` 下的暫存目錄準備、驗證、掃描，全部通過才以 `os.replace` 換入，換入失敗時還原。`tests/test_artifact_fetch.py`：舊碼 4 failed、16 passed；套用後 20 passed（Windows 上的目錄換位測試包含在內）。marketplace 全套 340 passed、2 skipped | 同上 |
| PR #4531（agent-mesh `AuditLog.query` 的 `limit=0` 回傳空；`28b7bd71`） | 採用（移植） | 同一檔的 `get_entries_for_agent`、`get_entries_by_type` 一併改。這是行為契約變更，可能影響外部呼叫者：`limit=0` 從「全部」變成「無」，負的 `limit` 從「回傳截掉開頭的結果」（`entries[-limit:]` 的副作用）變成拋 `ValueError`。舊測試把 `limit=0` 當作「全部」釘住，PR 移除了與新契約矛盾的案例（審查者核對過只動了矛盾案例）。`git grep -E 'limit=0'` 在非測試程式碼沒有呼叫端。三個測試檔：舊碼 34 failed、58 passed；套用後 92 passed | 同上 |
| PR #4532（dashboard `get_live_traffic`、`get_audit_log` 的 `limit=0`；`f87bc0a6`） | 採用（移植） | 同為行為契約變更，可能影響外部呼叫者：`limit=0` 從回傳全部變成回傳空，負的 `limit` 從「回傳截掉開頭的結果」變成拋 `ValueError`。`tests/test_dashboard_limit.py`：舊碼 9 failed、6 passed；套用後 15 passed | 同上 |
| PR #4533（openai-agents-trust `AuditLog.get_entries(limit=0)`；`cdab125e`） | 採用（移植） | `tests/test_core.py`：舊碼 3 failed、27 passed；套用後 30 passed | 同上 |
| PR #4534（control-plane 四個歷史讀取點的 `limit=0` 與負值；`c5d39b41`） | 採用（移植，新增 `_limits.py`） | 只放新檔 `_limits.py`、不改讀取點時，`tests/test_history_limits.py` 11 failed（含 subtest）、24 passed；套用全部來源後 29 passed。完全不放 `_limits.py` 時是 collection 的 `ModuleNotFoundError` | 同上 |
| PR #4535（vector store `list_documents(limit=0)` 與負的 `top_k`；`0749da88`） | 採用（移植；`.cspell-repo-terms.txt` 補 `multimodal`） | `tests/test_vector_store_limits.py`：舊碼 5 failed、9 passed；套用後 10 passed | 同上 |
| PR #4536（`ResourceQuota` 拒絕負的上限；`cb41b6cb`） | 採用（移植） | `tests/test_resource_quota_validation.py`：舊碼 8 failed（含 subtest）；套用後 7 passed。零值仍合法且會拒絕請求，測試涵蓋 | 同上 |
| PR #4537（`AgentResourceQuota` 拒絕負的上限；`b5251a98`） | 採用（移植；`.cspell-repo-terms.txt` 補 `mbps`） | `tests/test_agent_resource_quota_validation.py`：舊碼 12 failed、18 passed；套用後 30 passed | 同上 |
| PR #4540（control-plane 的 `getting_started.py` 第 4 步；`80436415`） | 採用（移植） | 範例沒有測試。以 `yes '' \| python examples/getting_started.py` 實跑：舊檔在第 4 步 `get_audit_log(agent.agent_id)` 以 `TypeError: '<' not supported between instances of 'str' and 'int'` 中止；新檔印出「Found 6 audit entries」與 `Event: execution_completed`，走到第 5 步，exit 0 | 同上 |
| PR #4524（SQL 驗證器對換行分隔的 `EXEC xp_cmdshell`／`sp_*` 的特徵測試；`ca171442`，審查者指出測試註解對拒絕路徑的描述不實，見右欄） | 採用（只加測試，並在 fork 修正測試註解；`.cspell-repo-terms.txt` 補 `addrolemember`） | 上游審查者在 11-04 與 11-09 指出：原 PR 的區塊註解與 docstring 說拒絕來自 `statement.sql().upper()` 上的 `\s+` 正規式，實際不是。fork 實測（`sqlglot.parse`）：`EXEC\nxp_cmdshell`、`EXEC\nsp_configure`、`EXEC\nsp_addrolemember` 在 sqlglot 拋 `ParseError`，由驗證器的 fail-closed 分支拒絕；`EXECUTE\nxp_cmdshell` 解析成 `Command` 節點，由 Command 分支拒絕；四者都沒走到 `\s+` 正規式，把換行換成空白也照樣通過。fork 已把 `tests/test_sql_policy.py` 的區塊註解與四個 docstring 改成描述真正守住的性質（結果為拒絕、路徑是 ParseError 或 Command 分支、不守正規式），不改測試斷言。沒有程式改動，不是修正。5 個新測試在現碼就通過（`tests/test_sql_policy.py` 48 passed）。須先裝 `sqlglot`：未安裝時驗證器一律拒絕，4 個「應被擋」的測試會假綠，`test_multiline_select_still_allowed` 則紅（未裝時整檔 7 failed、38 passed，全是 `sqlglot not installed` 的 fail-safe 拒絕） | 同上 |

套用後的回歸比對（HEAD 的 `git archive` 與工作樹各跑一次，比較去重後的 FAILED／ERROR 清單）：agent-sre 1347 → 1376 passed，失敗與錯誤集合相同（24 failed、15 errors，來源是本機缺 otel 等套件）；agent-mesh 2556 → 2581 passed，集合相同（104 failed、46 errors）；control-plane 411 → 492 passed，集合相同（17 failed）；openai-agents-trust 24 → 30 passed，集合相同（2 errors）；rag-governance 148 passed；marketplace 340 passed、2 skipped；agent-discovery 91 passed。

### 不採用或 WATCH

| 項目 | 結論 | 證據與理由 | 重看條件 |
| --- | --- | --- | --- |
| commit `4aa6ac3`（#4059，`fix!`：HostSession 與 AGT adapter runtime 送快照契約的鍵；已合併） | WATCH（adoption pending，本機無法驗證） | 31 個檔，跨 `policy-engine`（Python SDK `_host.py`、Rego 與 Cedar 規則庫、`AGT-SNAPSHOT-1.0.md`）、`agent-os`、`agt-policies` 與三個範例 manifest。`git show 4aa6ac3 \| git apply --check --exclude=CHANGELOG.md` 對目前工作樹乾淨通過，所以不是衝突問題。這是破壞性契約變更（`BREAKING_CHANGES.md` 新增 62 行），`AGENTS.md` 的決策升級規則把跨 3 個以上套件與公開 API 破壞性變更列為先問維護者的事。規則庫改到 `agt_ifc.rego`、`agt_ifc_test.rego`，本機沒有 `opa`（`which opa` 無輸出）；commit 訊息明說只改一半會讓 monorepo 自相矛盾、所有遷移後的 manifest 失敗關閉，所以不拆開只取 Python 側 | 本機或 CI 取得 `opa`，且能跑 `policy-engine` 的 Cedar 測試與 `sdk/python` 的 `test_host.py`（需 `_native`，見 2026-10-30 盤點），再整批取上游版本並跑 `opa test` |
| PR #4489（trust-policy `matches` 允許有界量詞；head 變為 `0a85e63a`，仍 CHANGES_REQUESTED） | WATCH（維持不採用） | 上游依審查改成走訪 `re._parser` 的實作，審查者實測拒絕巢狀量詞與重複下的交替；但仍有未解決項目，且審查者指出兩個行為取捨：第一個無法評估條件的規則即使動作是 allow 也會拒絕；`^(\d{1,3}\.){3}\d{1,3}$`、`^(?:[a-z]+\.)*[a-z]+$` 這類現在可載入的 pattern 之後會載入失敗。fork 的釘住測試 `test_matches_rejects_nested_bounded_quantifier_redos` 保留 | 上游合併 |
| PR #4486（cmvk 保留 HTTP 狀態與伺服器錯誤細節；head 變為 `894979b9`，仍 CHANGES_REQUESTED） | WATCH（adoption pending，本機無法驗證） | 上游已依審查改成只取字串欄位並截 500 字元。PR 沒有測試；`agent-governance-typescript/agent-os-vscode` 沒有 `node_modules`，其 `npm test` 是 `node ./out/test/runTest.js`（需要 VS Code 測試主機）。issue #4485 同 | 上游合併；或本機能跑該套件的 TypeScript 測試 |
| PR #4490（CI 跑範例 Rego 測試；head 變為 `eac8852e`） | 不採用 | 上游改成 OPA 0.70.0（287 個測試）。仍只改 `.github/workflows/policy-validation.yml`，fork 的該 workflow 全閘在官方 repo，新 job 不會執行；理由同上一輪 | fork 要在自己的 CI 驗收範例 Rego 時，改以 fork 自己的 workflow 設計 |
| PR #4472（agent-sre incident 訊號歸併；head 變為 `67a12c4e`）、PR #4479（MCP 成本工具拒絕負值；head 變為 `def4fd95`） | 維持採用 | 上一輪移植的 PR，上游又推了新 head。`git apply -R --check --exclude=CHANGELOG.md` 把新 head 的 diff 反向套在 fork 工作樹上，兩個都乾淨通過，表示新 head 的內容已全在 fork 裡（差異只在 CHANGELOG） | 上游合併 |
| PR #4482（agent-os 文件連結；head `bbb2482e` 未變） | 維持採用 | 仍 open、head 未動 | 上游合併 |
| PR #4529（MCP server DID 探索與驗證；`d2009cc7`，CHANGES_REQUESTED）與 issue #4528（`TrustGatedMCPClient` 不驗證伺服器身分） | WATCH | issue 的缺陷在 fork 存在：`agentmesh/integrations/mcp/__init__.py` 的 `_discover_server_did`（修正前行號 446-449） 只回傳 `None`，`connect()` 在 `if server_did:` 之內才呼叫信任橋，所以不檢查就加入 `_connected_servers`（修正前行號 442）。修正是 PR #4529：新增 `server_identity.py` 並改動約 2200 行，屬新功能與安全模型變更（`AGENTS.md` 決策升級規則）；審查者要求處理拼字與其他項目，另有一位審查者留下關於逾時的意見。fork 目前沒有呼叫端依賴這條路徑。不等上游：fork 先做最小緩解（見下一節「`TrustGatedMCPClient` 在 fork 改為失敗關閉」），#4529 合併後換成上游版本 | 上游合併 #4529 |
| issue #4527（`@microsoft/agent-governance-opencode` 5.0.0 在 OpenCode 2.2.5 載入失敗，V1 與 V2 外掛契約） | WATCH | 缺陷在 fork 存在：`agent-governance-opencode/package.json` 版本 5.0.0，`src/index.mjs:247` 是 `export default AgtGovernance`（V1 函式，沒有 `id`、`setup`）。沒有修正 PR；本機沒有 OpenCode，也沒有 `@opencode-ai/plugin` v2，無法驗證載入。外掛載入失敗代表治理沒有啟用 | 上游有修正 PR，或本機能安裝 OpenCode 2.2.x 重現 |
| PR #4525（`examples/gov-substrate`，Governance Substrate 整合；`824c2d27`，2457 行） | 不收 | 新增第三方產品的整合範例，PR 本文自稱是 RFC #4298 的 Draft 實作。fork 沒有要修的缺陷；`AGENTS.md` 規定第三方整合要在整合真實、可歸屬且有用之後才進入。PR 說明含 Docker 隔離執行，本機未驗證 | 上游合併，且維護者要求這個整合 |
| PR #4530（ATR 同步 workflow 在產生檔為新檔時開 PR；`a30fdd52`） | 不採用 | 只改 `.github/workflows/sync-atr-community-rules.yml`，fork 的該 workflow 閘在官方 repo，不會執行；`.github/` 變更要另做安全審查 | 同 #4490 |

### 不採用：依賴升版

22 個已合併的 Dependabot commit／PR（#4493、#4495–#4511、#4514–#4516、#4519）與 4 個 open 的 Dependabot PR（#4494、#4517、#4518、#4520）：沿用前幾輪的結論，fork 自己跑 Dependabot，鎖檔取 fork 側。上游這次的 `package.json` 沒有 fork 在 TypeScript SDK、copilot 與 mcp-server 加的 `overrides`，整檔取上游會拿掉這些安全覆寫。逐項比對 fork 現況與上游目標：

| 項目 | fork 現況 | 判斷 |
| --- | --- | --- |
| `pypdf`（#4518，open：6.19.0 → 6.21.4） | `caas/requirements.txt:4` 與 `requirements.lock:8` 已是 `6.21.4` | 已存在 |
| `@hono/node-server`（#4517、#4520，open：1.19.17 → 2.1.6） | `policy-engine/sdk/node`、`mastra-agentmesh`、`mcp-server` 的鎖檔皆為 `2.1.3`，正是 GHSA-rmxm-3fg6-px4f 的修補版（`< 2.1.3` 受影響） | 已存在，不追 patch |
| `rustls`（#4514：0.23.45 → 0.23.46） | `agent-governance-rust/Cargo.lock`、`policy-engine/Cargo.lock` 皆 `0.23.46` | 已存在；`gh api '/advisories?ecosystem=rust&affects=rustls@0.23.46'` 為 0 筆 |
| `cedar-policy`（#4515：4.11.0 → 4.11.2） | `policy-engine/Cargo.lock` 為 4.11.1 | 落後一個 patch；`affects=cedar-policy@4.11.1` 為 0 筆；`cargo` 不在 PATH，無法建置驗證 |
| `qs`（#4516、#4519：6.15.2 → 6.17.1） | 六份鎖檔皆 `6.16.1`（高於上游舊值） | 落後一個 minor；`affects=qs@6.16.1` 為 0 筆 |
| `axios`（#4499）、`@typescript-eslint/*`（#4500、#4501） | `axios` 1.20.0（上游 1.21.0）；`@typescript-eslint` 8.70.1（上游 8.72.1） | 落後；`affects=axios@1.20.0` 為 0 筆 |
| .NET：`Microsoft.Agents.AI`（#4495）、`Microsoft.Extensions.DependencyInjection`（#4496）、`Microsoft.SourceLink.GitHub`（#4497）、`ModelContextProtocol`（#4498） | 1.22.0／10.0.12／10.0.401／2.2.0（上游 1.26.0／10.0.14／10.0.403／2.3.0） | 落後；本機無 .NET 測試環境驗證升版 |
| Python 開發工具下限（#4502–#4511） | `fastapi>=0.143.0`、`hypothesis>=6.169.0`、`ruff>=0.17.0`、`pytest-asyncio>=1.4.0`、`opentelemetry-sdk>=1.44.0`、`agent-mcp-governance` 的 `setuptools>=84.0.0`（上游 0.162.0／6.170.12／0.17.3／1.4.1／1.45.1／84.2.1） | 這些是相容性承諾，不為追新而調高（PLAYBOOK §1） |
| `docker/login-action`（#4493：4.6.0 → 4.7.0）、`actions/setup-python`（#4494，open：7.0.0 → 7.1.0） | `publish-containers.yml:120` 為 v4.6.0，該 workflow 閘在官方 repo；`setup-python` PR 改的是上游的多個 workflow | fork 自己跑 Dependabot |

`gh api '/repos/SanHsien/agent-governance-toolkit/dependabot/alerts?state=open&per_page=100' --jq length` 回傳 0，所以沒有因這些落後而開啟的告警。

### 順帶記錄

- 計數：這一輪移植的 open PR 為 15 個修正（#4512、#4513、#4521、#4522、#4523、#4531–#4540）加 1 個測試 PR（#4524）；已合併的產品 commit 只有 #4477 需要取上游版本（三個檔）。
- `.cspell-repo-terms.txt` 補了 `multimodal`、`mbps`、`addrolemember`；`vapt` 屬 #4480（Rego，仍 adoption pending，fork 的 Rego 檔不含上游修正），不補。
- `monitored` 重新釘選：移除已合併的 #4477、#4478、#4483、#4484、#4487、#4488、#4491、#4492；更新 head 的 #4472、#4479、#4486、#4489、#4490；#4482 不變；新增此次移植與 WATCH 的 #4512、#4513、#4521–#4524、#4529、#4531–#4540。
- `ROADMAP.md` 中期表補上 #4059、#4529／#4528、#4527 的重看條件。

### `TrustGatedMCPClient` 在 fork 改為失敗關閉（issue #4528 的最小緩解）

**決定**：`agent-mesh` 的 `agentmesh/integrations/mcp/__init__.py` 中，`connect()` 在已設定 `trust_bridge` 而 `_discover_server_did` 回傳 `None` 時，原本略過驗證、加入 `_connected_servers` 並回傳 `True`（失敗開放）；fork 改為記 warning 並回傳 `False`。沒有設定 `trust_bridge` 的行為不變。`connect` 的 docstring 寫明這是 fork 與上游的差異。

**警示**：`_discover_server_did` 目前仍是只回傳 `None` 的樁，所以在上游 #4529 合併並換入之前，**接上 `trust_bridge` 的 `TrustGatedMCPClient` 無法連上任何伺服器**。這是刻意的：不能驗證身分就不連線。

**證據**：既有測試 `test_connect_with_bridge_no_server_did` 把失敗開放的行為釘成 `True`；改名為 `test_connect_with_bridge_no_server_did_is_refused` 並改成斷言 `False`、`_connected_servers` 為空、`verify_peer` 未被呼叫。先紅後綠：改測試後 `tests/test_mcp_integration.py` 1 failed、79 passed；改程式後 80 passed。`git grep TrustGatedMCPClient` 顯示 `agent-mesh` 以外只有文件提及，沒有其他呼叫端。

**登記**：`FORK.md` 的差異表新增一列；`ROADMAP.md` 近期表新增「上游 #4529 合併後換成上游版本」。`tools/dev_check.ps1` 的分歧產品碼測試清單不加入此測試：該測試需要 `python-dateutil`、`email-validator` 與 agent-hypervisor、agent-os 的原始碼路徑，而 dev_check 的原則是只裝 `requirements-dev.txt`、不安裝產品套件。


## 2026-11-11：MCP 身分驗證缺口 B1–B5（獨立覆核發現，fork 修正）

**來源**：獨立覆核（另一個模型家族的唯讀審查，未改 repo）對 `5e97e0d6` 的 `agentmesh/integrations/mcp/__init__.py` 回報 5 個既有缺口，附重現腳本（對 fork 現碼逐項印出 `success=true`／`connected=true` 等結果）。上一節的 `connect()` 失敗關閉緩解只改了 client 的缺 DID 分支，沒有碰這些路徑。5 項都在 fork 重現（修前 `audit_mcp.py`：`server_unverified_invoke.success=true`、`server_card_fallback_despite_bridge_denial=true`、`client_rejected_handshake_result_connect=true`、`connected_after_failed_reconnect=true`、`falsey_bridge_connect=true`）。

**與上游 #4529 的關係**（`gh pr diff 4529`，head `d2009cc7`，仍 CHANGES_REQUESTED）：#4529 只改 `TrustGatedMCPClient`（server DID 探索、註冊表繫結、簽章與挑戰），**沒有動 `TrustGatedMCPServer`**，所以 B1、B3 完全不涵蓋；B2 只在 client 的 bridge 路徑涵蓋一半（`peer.verified if hasattr(peer, "verified") else bool(peer)`，仍接受任何有 `verified` 屬性或真值的物件，server 端不變）；B4 沒有涵蓋（失敗不撤銷 `_connected_servers`）；B5 沒有涵蓋（沿用 `if self.trust_bridge:`）。因此 fork 這次不移植 #4529 的做法，只自行設計，並刻意保持 client 的 `connect()` 結構與 #4529 的 bridge 路徑相近以利日後合併。

| 編號 | 嚴重度 | 修正 | 紅 → 綠 |
| --- | --- | --- | --- |
| B2 | 高 | `verify_peer()` 回傳真實 `HandshakeResult`（`verified=False` 仍 truthy）。改以共用函式 `_verified_peer` 判斷：只接受 `HandshakeResult` 且 `verified is True`、`peer_did` 等於被查的 DID，或最簡 adapter 回傳的純 `bool True`；其他型別（`None`、字串、dict、mock、仿冒物件）一律拒絕。server `verify_client` 與 client `connect` 共用 | 新測試 `tests/test_mcp_identity_enforcement.py`（用真實 `HandshakeResult` 與真實 `TrustBridge`）：B2/B3/B5 三組合計修前 22 failed、7 passed，修後全過 |
| B3 | 高 | bridge 拒絕、例外或型別不符一律終局，**移除 card `trust_score` fallback**。沒有 bridge 時 `verify_client` 也拒絕：card 的自報分數沒有簽章、issuer、DID 綁定、有效期，不是身分證明。`client_card` 參數保留但忽略 | 同上 |
| B5 | 低 | server 與 client 兩處「bridge 是否存在」改 `is not None`；空容器型（`__bool__` 為 False）bridge 仍會被詢問，拒絕仍然有效 | 同上 |
| B1 | 高 | `verify_client` 成功時記錄一筆 grant（trust score、capabilities、sponsor 狀態，取自 `HandshakeResult`），綁定產生它的 bridge 並隨 10 分鐘 TTL 失效；`invoke_tool` 在查工具名稱之前先要求有效 grant，所有閘門（分數、capability、sponsor）都用 grant 內的值，`caller_trust_score`／`caller_capabilities` 參數保留簽名但被忽略（較大的自報值只記 warning）。`trust_verified` 只在身分、分數、capability、sponsor 全過後才設。`require_human_sponsor` 現在強制：新增選用參數 `identity_registry`（放在建構子最後，不破壞位置參數），以註冊表的 `sponsor_verified is True` 為唯一依據（每次 `invoke_tool` 當下查，不快取進 grant，所以註冊表撤銷或換掉 `identity_registry` 下一次呼叫就生效），沒給就是所有人都過不了 sponsor 工具。換掉 `trust_bridge` 使既有 grant 失效；單獨寫進 `_verified_clients` 的時間戳不算 grant | 16 failed、29 passed（含已通過的 B2/B3/B5）→ 全過 |
| B4 | 中 | `connect()` 一開始就撤銷該 URL 的舊狀態，之後任何失敗路徑（缺 DID、bridge 拒絕、bridge／探索例外、URL 檢查失敗）都不會留下舊的連線；驗證例外改為回傳 `False`（原本直接往外丟）。連線綁定已驗證的 server DID 與 bridge（`_connection_bindings`），`invoke()` 用 `_is_connected`，bridge 被換掉就視為未連線；驗證期間 bridge 被換掉不記錄連線 | 9 failed、46 passed → 全過 |

**行為變更（對外部呼叫者）**：(1) `invoke_tool` 不再憑自報分數執行，呼叫端必須先 `await server.verify_client(did)`；(2) 沒有 `trust_bridge` 的 server 拒絕所有 client；(3) `require_human_sponsor=True` 的工具需要 `identity_registry`；(4) `connect()` 遇到 bridge 例外回 `False`。純 `bool` bridge adapter 仍可通過 `verify_client`，但沒有分數也沒有 capability（只能呼叫 `min_trust_score=0` 且不要求 capability 的工具）。`docs/integrations/mcp-trust-guide.md` 的 server 一節已改寫；`docs/specs/MCP-SECURITY-GATEWAY-1.0.md` 第 21.10 節的 invoke 範例仍是上游契約，未改。

**既有測試的處理**：`test_mcp_integration.py`、`test_negative_security.py` 的 `invoke_tool` 呼叫改走測試 helper `_verified_invoke`（先經 bridge 以 `HandshakeResult.success` 驗證該 DID 的分數與 capability，再呼叫），其餘斷言不變；三個把 card 當身分證明的測試改成斷言拒絕或改走 bridge；兩個直接寫 `_verified_clients` 的快取測試改成先經 bridge 驗證，並新增「單獨的快取時間戳不算驗證」。

**驗證**：`pytest tests/test_mcp_identity_enforcement.py tests/test_mcp_integration.py tests/test_negative_security.py tests/test_http_middleware.py`：316 passed、35 skipped（其中新檔 55 passed、`test_mcp_integration.py` 81 passed）。agent-mesh 全套（`--continue-on-collection-errors`，本機缺 fastapi、otel 等套件）：修前（`git archive 5e97e0d6`）68 failed、3663 passed、21 errors，修後 68 failed、3719 passed、21 errors；去重後 FAILED／ERROR 清單逐行相同（89 行），多出的 56 個 passed 是新增測試。獨立覆核的重現腳本在修後全部翻轉：`server_unverified_invoke.success=false`、`server_card_fallback_despite_bridge_denial=false`、`client_rejected_handshake_result_connect=false`、`server_rejected_handshake_result_cached=false`、`connected_after_failed_reconnect=false`、`falsey_bridge_connect=false`；`no_bridge_connect=true` 是文件載明的未驗證模式。

**未涵蓋與殘餘風險**：(1) `verify_peer(did)` 本身只證明註冊表與 handshake 結果，不證明「請求者控制該 DID 的私鑰」；`invoke_tool` 的呼叫端若把未受信請求的 `caller_did` 直接傳入，仍需自己的請求層證明（簽章或 session）。這是 `TrustBridge` 契約，不是本次範圍。(2) 沒有 bridge 的 client 仍是「未驗證連線」（既有文件行為），connected 不等於已驗證。(3) card 簽章驗證沒有實作，是移除而非補強。(4) `tools\dev_check.ps1` 不列入這些測試：它們需要 `python-dateutil`、`email-validator`、agent-hypervisor 原始碼路徑，沿用上一節的理由。

**合併 #4529 時**：取上游的 `server_identity.py` 與 client 的 registry 路徑；`TrustGatedMCPServer` 整段（`verify_client`、`_VerifiedGrant`、`invoke_tool`）保留 fork 版；`connect()` 保留「先撤銷、例外回 `False`、`_verified_peer`、`is not None`、綁定」，把 #4529 的 `peer.verified if hasattr(...) else bool(peer)` 換成 `_verified_peer`。上游 registry 分支成功時只做 `self._connected_servers.add(server_url)`，合併時**必須同時寫入 `self._connection_bindings[server_url] = _ConnectionBinding(server_did, bridge)`**（registry 路徑的 `bridge` 可為 `None`），否則 `_is_connected` 會把它判為未連線。`test_mcp_identity_enforcement.py` 在合併後仍應全過；#4529 的 `test_mcp_server_verification.py` 若用 `bool(peer)` 假設的 mock 需改用 `HandshakeResult`。

## 2026-11-11：上游審查第八輪（48f04e5a → 81a399b8）

**範圍**：13 個 commit（`48f04e5a..81a399b8`，全部是依賴升版）、PR #4542–#4558 共 17 個、issue #4559。水位：commit `48f04e5a` → `81a399b8`、PR 4540 → 4558、issue 4528 → 4559。PR #4541 在 GitHub API 回 404，不計入。

**monitored 重新釘選**（`check_upstream_updates.py --strict` 報告的 8 個變動）：#4472 head `67a12c4e` → `05543705`；#4479 `def4fd95` → `1115f600`；#4489 `0a85e63a` → `22b485a0`；#4524 `ca171442` → `5f9d1afc`；#4531 `28b7bd71` → `9e9f02a5`；#4521、#4522、#4523 head 未變，狀態由 open 轉 draft。#4529 head `d2009cc7` 未變。

**方法**：`gh pr diff` 唯讀取得 diff 存入暫存目錄；掃描長空白、`eval`／`new Function(`／`child_process`／`curl |`、長 base64／hex、零寬與雙向控制字元、`ignore previous` 類句型：除了 `#4472`、`#4479`、`#4531`、`#4542` 的正常程式文字外沒有命中。新 head 以 `git fetch upstream pull/<n>/head`（唯讀，只寫 FETCH_HEAD）取得後比對 fork 檔案。

### 採用：PR #4542（plugin.json 的 `author` 為物件時 marketplace 崩潰；head `a8eb366a`）

**問題在 fork 存在**：`agent-marketplace/src/agent_marketplace/schema_adapters.py` 的 `adapt_to_canonical` 直接把 `author` 原值傳給 `PluginManifest`，物件或 `null` 會丟出 pydantic `ValidationError`；`plugin verify`／`plugin evaluate` 只接 `MarketplaceError`，所以是 traceback 而不是報告。審查者 CHANGES_REQUESTED 只針對 PR 本文的 AI 揭露勾選，審查者自己確認「fix reads right」，依 2026-11-10 的採用規則處理。CHANGELOG 不動。

- 先紅：只套測試檔。`pytest tests/test_schema_adapters.py`：6 failed、33 passed（失敗項為 author 物件 ×2 格式、無 name 取 email、`null`、不可用型別、CLI verify 物件作者）。
- 後綠：再套 `schema_adapters.py`。同檔 39 passed；`pytest tests`（agent-marketplace 全套）346 passed、2 skipped。

### 採用：PR #4531 新 head（`9e9f02a5`，三個 commit：`3d350615`、`260878ee`、`9e9f02a5`）

fork 已有 `_tail` 與 `limit=0`／負值的行為（2026-11-10 採用的舊 head），新 head 的實質差異只有兩處：

- 測試：`test_audit_index_consistency.py`、`test_audit_reader_consistency.py` 的 limit 參數加入 `None` 與 `0`，並改用與契約一致的期望值。這兩個測試 fork 現碼本來就通過，屬於把契約釘住，**不是紅綠修正**（沒有紅燈可拍）。
- 型別註記：`audit.py` 三處 `Optional[int]` 改為 `int | None`，與上游一致；行為不變。

採用方式是取上游新 head 的 `audit.py`、兩個測試檔。`tests/test_audit_index_consistency.py`、`tests/test_audit_reader_consistency.py`、`tests/governance/test_audit_query_limit.py` 合計 101 passed。為回歸，對 agent-mesh 所有引用 AuditLog 讀取器的測試（25 檔、排除需要 fastapi 的 `engine_api`）做修前（`git archive HEAD` 解到暫存目錄）與修後比對：FAILED／ERROR 去重清單逐行相同（7 行，屬本機缺套件的既有失敗），修後 465 passed、33 skipped。

### 維持採用：PR #4472（`05543705`）、#4479（`1115f600`）

上一輪移植的內容。`git apply -R --check --exclude=CHANGELOG.md` 把新 head 的 diff 反向套在 fork 工作樹上，兩者 exit 0，表示新 head 內容已全在 fork 裡（差異只在 CHANGELOG）。

### 維持採用：PR #4524（`5f9d1af`，head 只改註解）

fork 已把 `tests/test_sql_policy.py` 的區塊註解與四個 docstring 改成描述實測的拒絕路徑（ParseError fail-close 與 Command 分支）。新 head 的註解描述相同事實的不同版本，`git diff` 對比後只有註解與 docstring 行不同，斷言行一致。**保留 fork 的註解**，不回退到上游文字。`.cspell-repo-terms.txt` 保留 fork 補上的 `multimodal`、`mbps`、`addrolemember`；上游新 head 多了 `vapt`（屬 #4480，fork 不補，同 2026-11-10 的記載）。

### 維持不採用：PR #4489（WATCH，head `22b485a0`）

仍 CHANGES_REQUESTED（上游審查者：spell-check 在新 head 仍紅，`subpattern`、`SUBPATTERN`、`unevaluable`；PR 本文未說明兩個行為取捨）。新 head 的取捨是：無法評估的條件即使該規則的動作是 allow 也會直接拒絕，而既有的 `^(\d{1,3}\.){3}\d{1,3}$` 這類 pattern 會在載入時失敗。這是安全模型的行為變更，`AGENTS.md` 的決策升級規則要先問維護者，所以不採用。fork 的釘住測試 `test_matches_rejects_nested_bounded_quantifier_redos` 保留。重看條件：上游合併。

### 維持：PR #4521、#4522、#4523（轉 draft，head 未變）

內容與 2026-11-10 的採用相同，head 未動，只改狀態。維持採用，`monitored` 的 state 改為 `draft`。上游轉 draft 不代表內容失效；fork 的程式已在 2026-11-10 紅綠驗證過。

### 維持 WATCH：PR #4529（head `d2009cc7` 未變）

沿用 2026-11-10 與 2026-11-11 的合併步驟，不重複。

### 不採用：依賴升版（13 個 commit 與 PR #4545–#4558 中已合併的部分）

commit `e6adb0e`（cedar-policy 4.14.1）、`b2948b6`（Microsoft.Agents.AI 1.27.0）、`a2090c3`（ModelContextProtocol 2.3.1）、`0b61661`（JavaScript 開發工具群組）、`c6c7d18`（jest 30.x 測試依賴）、`a57eba2`（@modelcontextprotocol/sdk）、`d9bf132`（Python 開發工具群組）、`14a03ff`、`3bb736b`、`74d5e4f`、`79d8781`、`2bff9e8`、`81a399b`（pydantic、hypothesis 的相容性下限）。

沿用依賴升版的規則：fork 自己跑 Dependabot，鎖檔取 fork 側；開發依賴的下限是相容性承諾，不為追新而調高（`docs/PLAYBOOK.md` §1）。fork 現況（實際 grep 結果）：`agent-governance-rust/Cargo.toml` 的 `cedar-policy = "=4.13.0"`；`agent-governance-dotnet` 的 `Microsoft.Agents.AI` 為 `1.22.0`、`ModelContextProtocol` 為 `2.2.0`；`agent-os/extensions/mcp-server/package.json` 的 `@modelcontextprotocol/sdk` 為 `^1.32.1`；`agent-mesh/pyproject.toml` 的 `python-dateutil>=2.9.0.post0,<3.0`。

### 不採用：PR #4543、#4544、#4554（open）

- #4543（`actions/setup-dotnet` 6.0.0 → 6.1.0）：只改 `.github/workflows/`。fork 的 workflow 閘在官方 repo，不會執行；`.github/` 變更要另做安全審查。
- #4544（`regorus` 0.13.0 → 0.14.1，`agent-governance-rust`）：依賴升版。fork 的 `regorus = "=0.12.0"` 由 fork 的 Dependabot 處理。
- #4554（`python-dateutil` 範圍改為 `>=4.0.0,<5.0`，agent-mesh 的開發依賴）：主版本跳升，fork 的 `pyproject.toml` 仍是 `<3.0`。依賴升版規則，由 fork 的 Dependabot 決定。

### 延後：issue #4559（protocol-facets UNKNOWN 動詞契約在三個 port 不一致）

**觸發條件**：上游開出修正 PR（作者自己說會跟進 Go 修正），或維護者確認跨 port 契約。

**fork 的缺陷存在**（靜態核對，未實跑）：

- Go：`agent-governance-golang/packages/agentmesh/protocol_facets.go` 第 252 行 `verb = "UNKNOWN"` 之後，第 255 行仍 `tables := extractTables(query, verb)`，UNKNOWN 動詞會帶出表名，與 TS 的 `UNKNOWN_SQL_FACETS` 契約不符。
- CTE：`agent-governance-typescript/src/protocol-facets.ts` 第 166–169 行，`WITH` 走 `detectCteInnerVerb`，後面的無法辨識動詞不會被歸為 UNKNOWN。

**延後的理由**：issue 只指出契約不一致，沒有修正 PR，作者也說契約要先確認。這一輪的審查範圍是上游已有的 PR 與 commit。fork 的 Go 與 TS 修正屬於產品碼分歧，要先決定契約，再決定由 fork 先修或等上游。

### 順帶記錄

- 水位推進：`reviewed_through` → `81a399b82be359d3cb5e5024be6d7bcca764ba8e`、`reviewed_pr_through` → 4558、`reviewed_issue_through` → 4559。
- `monitored` 重新釘選同上方；新增的審查結果（採用 #4542、#4531 新 head）不需要新增 monitored 項目。
- `ROADMAP.md` 中期表補上 #4559 的重看條件。

## 2026-11-21：GitHub 停用本 fork 的 Actions 後，在 API 層停用 42 支有 guard 的上游 workflow

**背景**：GitHub 以「scale of GitHub Actions usage」為由停用本 fork 的 workflow（Actions 頁 banner；
API 的 `actions/permissions` 仍是 `enabled`、workflow `state` 仍是 `active`，API 看不出來）。最後一次
completed 的 run 是 11-11 13:10Z；11-12 23:44Z 起 Dependabot run 全部 queued，每天 06:00 的 CI 排程
從 11-12 起沒有 run。

**量測**（10-31～11-17，job 時長進位到整分鐘，Windows ×2）：399 個 run、683 加權分鐘，約 281／週，
幾乎全是 fork 自己的 Windows 驗收（`fork-product-windows.yml` 254／週、`fork-maintenance.yml` 16／週）。
有 guard 的上游 workflow 算力是 0（所有 job skipped），但仍產生約 330 個 run（約 135／週），其中約 42
個是排程觸發（CI 每天 06:00、stale 每天 01:30，另有 9 支每週）。

**決定**：以 `gh workflow disable` 停用全部 42 支有 `if: github.repository == 'microsoft/agent-governance-toolkit'`
guard 的上游 workflow，檔案不改；job 層 guard 留著當第二層防線。fork 自己的 `fork-maintenance.yml`、
`fork-product-windows.yml`、`upstream-check.yml`、`dependency-freshness.yml` 維持啟用。

**理由**：這 42 支在 fork 上本來就一個 job 都不跑，停用不損失任何覆蓋。用量已經很精簡卻仍被停，表示
算力不是唯一條件；banner 點名的是「繼承自上游、在 fork 上沒用的排程與事件」，最像的就是這些每週約 135 個
skipped run（推論，未證實）。

**停用清單（workflow id）**：`ai-contributor-guide.yml`（344332303）、`ai-owasp-compliance.yml`（344332304）、`ai-pr-review.yml`（344332305）、`ai-release-notes.yml`（344332306）、`ai-repo-health.yml`（344332308）、`ai-security-scan.yml`（344332309）、`ai-spec-drafter.yml`（344332311）、`benchmarks.yml`（344332314）、`cflite.yml`（344332316）、`ci-generation-check.yml`（344332317）、`ci.yml`（344332318）、`codeql.yml`（344332319）、`contributor-check.yml`（344332320）、`dco.yml`（344332321）、`dependency-review.yml`（344332323）、`docs-quality.yml`（344332324）、`docs.yml`（344332325）、`e2e-python.yml`（344332326）、`labeler.yml`（344332328）、`license-check.yml`（344332329）、`license-headers.yml`（344332330）、`policy-engine-ci.yml`（344332331）、`policy-validation.yml`（344332332）、`pr-size.yml`（344332333）、`pr-title-check.yml`（344332334）、`publish-containers.yml`（344332335）、`publish.yml`（344332336）、`quality-gates.yml`（344332337）、`redteam-benchmark.yml`（376910165）、`sbom-diff-comment.yml`（344332338）、`sbom-diff.yml`（344332339）、`sbom.yml`（344332341）、`scorecard.yml`（344332343）、`secret-scanning.yml`（344332344）、`spell-check.yml`（344332345）、`stale.yml`（344332346）、`supply-chain-check.yml`（344332347）、`sync-atr-community-rules.yml`（344332348）、`v4-removal-ratchet.yml`（344332350）、`weekly-security-audit.yml`（344332351）、`welcome.yml`（344332353）、`workflow-lint.yml`（344332355）。

**預估效果**：加權分鐘不變（約 280／週，幾乎全是 Windows 驗收）；run 數從每週約 165 降到約 30。

**還原**：單支 `gh workflow enable <id 或檔名> -R SanHsien/agent-governance-toolkit`；全部還原：
`gh api repos/SanHsien/agent-governance-toolkit/actions/workflows --paginate --jq '.workflows[] | select(.state=="disabled_manually") | .id' | ForEach-Object { gh workflow enable $_ -R SanHsien/agent-governance-toolkit }`（PowerShell）。

**何時重新檢視**：(1) 同步上游帶進新的 workflow 時，新檔照舊加 guard，並同樣在 API 層停用（否則它會是
唯一一支仍在建立 run 的上游 workflow）；(2) Actions 重新啟用後兩週，每天看
`gh run list -R SanHsien/agent-governance-toolkit -L 5` 最新 run 的時間——停用門檻沒有官方數字，
做完這些不保證不再被停；(3) 決定要在 fork 上跑某支上游 workflow 時，要同時移除 guard 與 `enable`。

**限制**：本次 commit 推上去時本 fork 的 Actions 仍在停用狀態，不會有任何 CI run；驗證只有本機
`tools/dev_check.ps1`。

## 2026-11-22：copilot-instructions 路徑校正與 mcp-kernel-server 工具契約（prompt 稽核）

**背景**：prompt 稽核（批次 7）指出三件事，逐項以 repo 實查後套用：

1. `.github/copilot-instructions.md` 的架構與建置段寫 `packages/…`、root `pip install -e ".[full]"`、`requirements/docs.txt`、`demo/`、`pipelines/`、root `fuzz/`、`notebooks/`，repo 都沒有；Rust crate 名寫 `agent-governance`、`agent-governance-mcp`，實際（`agent-governance-rust/*/Cargo.toml`）與同檔已註冊清單都是 `agentmesh`、`agentmesh-mcp`。上游 HEAD 一樣錯。改成實際位置：`agent-governance-python/`、`agent-governance-typescript/`、`agent-governance-rust/`、`agent-governance-python/agent-os/extensions/mcp-server/`、`agent-governance-python/requirements/ci-docs.txt`、`examples/demos/`、`.github/pipelines/`、`agent-governance-python/{fuzz,notebooks}/`；Python 安裝改成在各套件目錄跑 `pip install -e ".[dev]"`（只確認過 `agent-os` 有 `dev` extra，所以註明 extras 依套件而異）。
2. `mcp-kernel-server` 的 `governed_agent` prompt 手寫 5 個工具，實際註冊 8 個（缺 `verify_code_safety`、`cmvk_review`、`get_audit_log`）；工具清單由 MCP `tools/list` 提供，刪掉這段。
3. `tools.py` 8 個 tool description 都只有一行。逐一讀實作後改寫成契約，重點是呼叫端讀了會做錯的地方：`cmvk_verify` 不呼叫任何模型、結果由 claim 的雜湊決定、忽略 `models`／`context`；`cmvk_review` 是 regex 檢查加雜湊挑選的「模型」結果，`consensus` 不是真的一致度；`kernel_execute` 允許的動作只回 stub、`file_write`／`send_email` 沒有 host 的 approval provider 一律拒絕、拒絕時回 `SIGKILL:` 開頭的錯誤；`iatp_sign` 的簽章是無金鑰的 SHA-256；`iatp_verify` 對未登錄的 agent 用內建模擬 manifest（分數 8，會通過 `trusted`）；`iatp_reputation` 只存在行程記憶體、slash 不能復原；`get_audit_log` 沒有任何工具寫入，空結果不代表沒有動作。只改字串，不改行為。

**不套**：稽核另提的「200 words max per review」拿掉字數上限——不套。這條來自上游 `b475d04a`（#1600）刻意為 AI review bot 太冗長而加的字數上限，與 `ai-pr-review.yml` 一致，讀者是 Copilot code review，不是本次目標模型；有出處的規則不靠稽核意見拿掉。

**驗證**：`mcp-kernel-server` 的 `pytest tests`（`.[dev]`）142 passed；沒有測試斷言 prompt 或 description 內容。

**同步上游**：三個檔都是上游檔。上游若修正同一段，以上游版為準，再核對本段列的事實是否仍成立。

## 2026-11-23：mcp-kernel-server 的工具寫入 audit log；dnspython 升 2.9.2

**背景**：prompt 稽核順帶發現 `get_audit_log` 永遠回空。實查根因：`GetAuditLogTool.log_entry` 是唯一的寫入點，但 `src/` 內沒有任何呼叫端（`grep log_entry` 只有定義與測試）；`audit://{agent_id}/log` 資源則是寫死的 `"entries": []`。上游 HEAD 相同。

**改法**（行為變更，fork 分歧產品碼）：

- `tools.py` 新增 `_record_audit()`，會做判定或改狀態的工具每次呼叫寫一筆：`kernel_execute`、`verify_code_safety`、`iatp_verify` 寫 `allowed`／`blocked`；`cmvk_verify` 寫 `cmvk_verify`；`cmvk_review` 寫 `cmvk_review`；`iatp_reputation` 的 slash 寫 `reputation_slash`。`iatp_sign`（無狀態、無判定）、reputation query 與 `get_audit_log` 本身不寫。
- 只記識別碼、判定、大小與理由，不記送進來的程式碼、claim 或簽署內容（`cmvk_verify` 只記 claim 的 SHA-256 前 16 碼）——audit log 會經 `get_audit_log` 回給任何呼叫端。
- `stats.allowed_total` 原本是 `total - blocked`，有了其他型別後會把 `cmvk_review` 等算成 allowed；改成只數 `type == "allowed"`。`filter.type` 的 enum 加 `cmvk_verify`、`reputation_slash`。`log_entry` 改為複製傳入的 dict 再加時間戳，不再改寫呼叫端物件。
- `server.py` 的 `audit://{agent_id}/log` 改讀同一份記憶體 log、依 `agent_id` 過濾。仍只存在行程記憶體、上限 1000 筆、重啟即失。tool description 依此改寫。
- `tools/dev_check.ps1` 加跑整個 `mcp-kernel-server/tests`（只用標準函式庫）；`requirements-dev.txt` 加 `pytest-asyncio>=1`。

**驗證**：先跑基準 142 passed；改後 150 passed（新增 `tests/test_audit_writes.py` 8 條；`test_integration.py` 原本手動呼叫 `log_entry` 後才查得到，改成斷言 server 自己寫入）。`dev_check.ps1` 全綠。

**dnspython**（Dependabot #346，high，`agent-hypervisor/uv.lock`，2.9.0 → 2.9.2）：`uv lock --upgrade-package dnspython` 會因 lock 與 pyproject 脫節而重鎖整份（860 行），所以比照 `a515cd22` 只換 dnspython 一個 block。驗證：hypervisor `.venv` 換成 2.9.2 後 `email_validator.validate_email` 正常；`pytest tests` 在 2.8.0 與 2.9.2 都是 93 failed／571 passed／9 errors，數字相同，失敗是既有的（`'coroutine' object has no attribute 'sso'` 等，`.venv` 裝的 core 與測試不同步），與這次升級無關。其餘 31 個告警（medium／low，hono、@hono/node-server、rustls、opentelemetry-api）記在 ROADMAP。

**同步上游**：`tools.py`、`server.py`、兩個測試檔是上游檔。上游若自己接上 audit 寫入，以上游版為準，再核對「不記內容」與 `allowed_total` 兩點是否仍成立。

## 2026-11-26：Node SDK 採用 Hono 安全更新

`8ae1294e` 將 `hono` 升至 4.13.22、`@hono/node-server` 升至 2.1.6，處理
Dependabot #343／#339／#331／#327／#335／#317。鎖檔只動這兩個套件。
本機 Windows 以 MSVC x64 建出 N-API 模組並核對 OPA 0.70.0 雜湊。npm 子 shell 找不到 `node`，
所以改用絕對路徑執行套件的 TypeScript 建置和同一組 Node 測試，125 項通過、1 項略過，
兩項 bundled OPA 測試都通過。GitHub Windows job 139885590870 以 Node 22 跑原封不動的
`npm run test:ci`，並確認兩項 bundled OPA 測試未略過，結果通過。

## 2026-11-26：Cloud Board 採用成套 OpenTelemetry 安全更新

Dependabot #345：將 `opentelemetry-api` 與 `opentelemetry-sdk` 一起升到 1.45.2，並將
`opentelemetry-instrumentation-fastapi` 升到 0.66b2。SDK 與 instrumentation 都要求
semantic conventions 0.66b2。三個直接依賴的版號與 PyPI 雜湊也寫入 `requirements.lock`。
Docker 使用 `requirements.txt`，因此驗收依該檔案在 Windows Python 3.11 隔離環境安裝 58 個套件，
`uv pip check` 通過，`tests/cloud_board` 39 項通過。未以舊的 `requirements.lock` 全量安裝，
其中與此次更新無關的版本差異仍在。Node SDK 的 6 筆仍等 Windows 原生工具與 OPA 驗收。

## 2026-11-25：Dependabot 分流與 ruff 下限更新

**範圍**：僅工作分支 `codex/deps-1125`，基準 `d2c294b8`；不推送、不改其他分支、不執行遠端 CI。原 31 筆是歷史快照，這次 `gh api repos/SanHsien/agent-governance-toolkit/dependabot/alerts?state=open --paginate` 回傳 27 筆（medium 23、low 4）。本地修補覆蓋 20 筆，延後 7 筆；遠端仍是 open，未宣稱關閉。

**歸屬**：依本輪定義，固定讀取 microsoft 上游 main `3233be2338816257700a8dbdf531a21b9f359582`，由 Contents API 取 blob SHA，與本地 `git hash-object --path=<path> <path>` 比對。五個檔案都不同，皆為 fork-owned；此詞只表示逐檔不同，不表示整個產品由 fork 原創。upstream-owned 為 0，因此沒有 follow upstream 項目。日後遇到與上游完全相同的告警檔案時不修改，待上游修補合併、同步上游或檔案開始分歧再重查。

| 告警 manifest | 本地 blob | 上游 blob |
| --- | --- | --- |
| `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `5b41beda32991ef0f256e2a71b4be086f7239c11` | `56d35789e2cc619946f18e58a9c6adb6244d0570` |
| `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `1d7918194ecea6cd8b0f13742c4d572cbb164da1` | `755be228bc3858fb6f43cb6cb997650a0021595d` |
| `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | `1e80d26292a61685aeaeb346492c178dab8efede` | `29b3540967a437a1821e048f575034e342950de1` |
| `policy-engine/sdk/node/package-lock.json` | `d40f1e1e10626a433496f3424df6bd5f80c4dde5` | `d73f52049a1a6f1069f293939321881f267a4487` |
| `agent-governance-python/agent-os/services/cloud-board/requirements.txt` | `75bbac8e41ae42005e51f144d5c89dc53966c9d1` | `55e177b6cffe0f18b9450279730b75c2c1697e3f` |

**分流表**：同 manifest／package 的告警合併一列，保留全部編號與嚴重度；所有列皆 fork-owned。

| Package | Ecosystem | Manifest path | Severity／告警編號 | Fixed version | 決定 |
| --- | --- | --- | --- | --- | --- |
| hono | npm | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | medium #341 #337 #329 #325；low #333 | 4.13.16 | 升為 4.13.21 |
| @hono/node-server | npm | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | medium #324 #320 | 2.1.6 | 升為 2.1.6 |
| hono | npm | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | medium #342 #338 #330 #326；low #334 | 4.13.16 | 升為 4.13.21 |
| @hono/node-server | npm | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | medium #323 #319 | 2.1.6 | 升為 2.1.6 |
| hono | npm | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | medium #344 #340 #332 #328；low #336 | 4.13.16 | 升為 4.13.21 |
| @hono/node-server | npm | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | medium #318 | 2.1.6 | 升為 2.1.6 |
| hono | npm | `policy-engine/sdk/node/package-lock.json` | medium #343 #339 #331 #327；low #335 | 4.13.16 | 延後，需原生驗收 |
| @hono/node-server | npm | `policy-engine/sdk/node/package-lock.json` | medium #317 | 2.1.6 | 延後，需原生驗收 |
| opentelemetry-api | pip | `agent-governance-python/agent-os/services/cloud-board/requirements.txt` | medium #345 | 1.45.2 | 延後，SDK 綁版衝突 |

**安全機械更新**：三個 Node 套件的 override 2.1.3 → 2.1.6；`npm update hono @hono/node-server --package-lock-only --ignore-scripts --no-audit --no-fund` 僅改兩個 package block，hono 4.13.13 → 4.13.21（同 major/minor 的修補版，超過最低修補版 4.13.16）。沒有改公開 API、其他依賴或產品程式碼。

**延後原因與觸發條件**：

- Node SDK 6 筆不修改。`cl`、`cargo`、`opa` 在此工作環境的 PATH 均不可用；既有 runbook 要求原生建置、OPA 與 hosted Windows 證據。本輪禁止推送，不能取得本次 hosted CI 實證，不能用 fork gate 替代。觸發條件為具備 Windows 原生工具與 OPA，且獲准取得對應提交 hosted 驗收後，再升兩項並跑 `npm run test:ci`。
- Cloud Board 1 筆不修改。PyPI 1.45.1 metadata 明定 `opentelemetry-sdk==1.45.1` 依賴 `opentelemetry-api==1.45.1` 和 `opentelemetry-semantic-conventions==0.66b1`。現有 instrumentation-fastapi 同樣綁 semantic-conventions 0.66b1；API 單升 1.45.2 會衝突，不能當成單點機械修補。觸發條件為同步選定相容 SDK／semantic-conventions／instrumentation 版本，解析並完成服務測試；`requirements.txt` 與 `requirements.lock` 都保持不變。

**ruff**：PyPI 與官方 release `https://github.com/astral-sh/ruff/releases/tag/0.17.6` 確認現行版 0.17.6，requires-python >=3.7；release notes 包含 F823／F841 修正。`requirements-dev.txt` 下限 0.16 → 0.17.6，安裝於本工作樹 `.venv`；`ruff check --select E9,F --target-version py310 tools` exit 0。此為該宣告實際服務的 fork lint 範圍，不宣稱全產品樹 lint。無需建立 ruff deferral。

**套件驗證**（依賴均在此工作樹，npm 使用 `npm ci --ignore-scripts`；保留全部 Git hooks 與 source build/test pre-hooks）：

- MCP proxy：`npm run build`、`npm test` exit 0，11 passed。
- MCP server：`npm run build`、`npm test` exit 0；原命令含 `--passWithNoTests`，實際沒有測試檔，只能主張建置及測試命令通過。
- Mastra：既有 provider-utils backport patch／`--check`、`npm run build`、`npm run lint` exit 0。`npm test` 首次 30 passed、1 failed，原因為 Git 的 GNU tar 將 C: 誤判為遠端主機。僅本次程序 PATH 優先使用 `C:/Windows/System32/tar.exe` 後，重跑 `npm test -- tests/pack-contract.test.ts` 1 passed、exit 0；合計 31 項均有通過證據，沒有改測試或系統設定。
- `python tools/check_dependency_freshness.py --strict --output .venv/dependency-freshness-report.md` exit 0，四個直接開發依賴皆 OK；open Dependabot PR 查詢為空。未執行遠端 workflow。
- Canonical gate：`pwsh -NoProfile -File tools/dev_check.ps1` exit 0（67 個工具測試、41 個 MCP 認證測試、150 個 MCP kernel 測試；compile、ruff 與 9 份 overlay 文件連結均通過）。此證據僅涵蓋 gate 列出的範圍。

## 2026-12-09：Dependabot minimatch／glob 告警（#351–#354）

三個 npm 套件（`agent-governance-typescript`、`agent-os/extensions/mcp-server`、`agent-os/extensions/copilot`，皆上游擁有的 manifest）的 `overrides`：`minimatch` 11.0.1 → 11.0.12（3 高）；`@isaacs/nonrecursive-glob-match` 釘版 1.0.3 → 1.1.0（minimatch 11.0.12 宣告 `^1.1.0`，舊釘版會讓依賴範圍不成立）；`agent-governance-typescript` 另加 `rimraf → glob 14.0.6`（#351，中；rimraf 6.1.3 原本帶 glob 13.0.6，只在 `clean` 腳本用）。上游同步這三份 `package.json` 時會衝突，以本條為準重做。
驗證：三處 `npm ci`＋`build` 通過；typescript `npm test` 43 套件、712 項通過；copilot 3 套件、17 項通過；mcp-server 沒有測試檔（`--passWithNoTests`）。

## 2026-12-18：Actions 再次被停權；上游 workflow 改成只能手動觸發

**背景**：12-18 09:43 FleetActionsCheck 發現 Actions 頁再次出現「scale of GitHub Actions usage」橫幅。
11-21 用 `gh workflow disable` 停用的 42 支上游 workflow，此時 API 全部又是 `active`。推論是維護者在
Actions 頁按 Enable 時一併重新啟用了它們（未證實）。12-04～12-18 共 308 個 run，加權耗時約 120 分鐘，
幾乎全是 `fork-product-windows.yml`；其餘約 290 個是有 guard 的上游 workflow 產生的 skipped 或
`startup_failure` run。

**決定**：不再靠 API 停用，改檔案。42 支有 `if: github.repository == 'microsoft/agent-governance-toolkit'`
guard 的 workflow，`on:` 只留 `workflow_dispatch`（原本就有 dispatch inputs 的保留 inputs），每支加
fork patch 註解指回本節；job 層 guard 不動。這樣按 Enable 也不會讓它們再產生 run。fork 自己的
`fork-maintenance.yml`、`fork-product-windows.yml`、`upstream-check.yml`、`dependency-freshness.yml` 不變。
必要檢查只有 `fork gate (windows-latest)`，屬於 `fork-product-windows.yml`，不受影響。

**還原**：同步上游時這 42 支的 `on:` 區塊會衝突，取上游版本即可恢復原觸發；要在 fork 上真的跑某支，
同時移除 guard 與本 patch。

**何時重新檢視**：(1) 同步上游帶進新的 workflow 時，新檔同樣只留 `workflow_dispatch`；(2) 重新啟用後
兩週內若再被停權，代表條件不在 run 數，下一步看 `fork-product-windows.yml` 的 Windows 用量。

## 2026-12-18：mastra-agentmesh 以 override 修 vite 嚴重告警（取代 Dependabot #68）

Dependabot #68（vite 8.3.5 → 8.4.4）產生的 lockfile 與 package.json 不同步，`npm ci` 失敗。改在
`mastra-agentmesh/package.json` 加 `"vite": "^8.3.7"` override 重建 lockfile（實裝 8.4.4），
依 `fork-product-windows.yml` 的 mastra 步驟在 Node 22 跑過：`npm ci`、補丁檢查、build、lint、31 項測試。
同告警的 mcp-server 已由 #67 合併。

## 2026-12-21：copilot-governance、mcp-proxy 以 override 修 vite 嚴重告警

延續 2026-12-18 mastra 一節。兩個套件加 `"vite": "^8.3.7"` override（實裝 8.4.4）。Node 22 內建的 npm 10.9.2
重解 lockfile 時拋 `Cannot read properties of null (reading 'edgesOut')`，改用 `npx npm@11 install --ignore-scripts`
產生 lockfile；之後 Node 22 自己的 `npm ci --ignore-scripts` 可正常安裝。驗證：copilot-governance 49 項、mcp-proxy
11 項測試通過，vite 不再出現在 `npm audit`。mcp-proxy 剩下的 glob 中度告警沿用 2026-12-09 的延後決定。

## 2026-12-23 MCP 伺服器身分驗證

採用上游 #4529（1656992c）的 server_identity.py、client 探索與簽章挑戰驗證及測試。registry 優先，只有 bridge 時仍須嚴格核對驗證結果。保留 fork 的 server 授權、重新連線先撤銷及連線綁定，並在 registry 被替換後撤銷連線。已合併的 #4529 移出監看，其餘上游審查水位不變。

## 2026-12-23 上游差異審查

上游 main 從 81a399b8 到 998f6ac4 共 117 筆，另比對 170 個新 PR、22 個更新的追蹤 PR。以 Git 讀取每份 diff，逐行掃描信任、工作流、發布及 Windows 關鍵字，將檔案路徑與 fork eeec9c76 比對。這是範圍審查，未對其餘產品做功能或安全背書。

- 採用 1656992c（#4529），保留前述 fork 保護。#4770、#4769 的 YamlDotNet 更新由 fork #69 處理，本線原為 18.1.0，已升到 18.1.2。其他依賴由 fork 自己的 Dependabot 依本線 manifest 更新。
- 保留本線 Windows gate 和發布限制。65461197 在上游 ci.yml 增加非阻擋 Windows job，與本線 fork gate 重疊。#4490 改政策工作流，#4659 涵蓋 57 個檔案，均不整批匯入。文件、範例及 changelog 保留本線 overlay。
- #4580、#4581、#4626、#4727 及 bc83c555、26ece697、f32b7b9e 涉及 policy SDK，包含不相容變更。本輪未改 policy SDK，不移植。#4524 只涉及測試及拼字，保留本線測試。#4489 已關閉，未採用。其餘舊追蹤項保留原採用範圍，更新監看版本，不匯入新差異。
- 其他產品差異延後至維護相應套件時再評估。例：c2e5be62 改 .NET WebhookApprover 的 NAT64 位址檢查，8cad9d8d 改 agentmesh-mcp 訊息簽章，兩者均不屬於這次的套件版本或 Python 連線驗證。
- 39 筆 issue 依標題分流。#4712 對應 8cad9d8d，#4658、#4660 對應 control plane 權限與事件歷史，#4562、#4567、#4569、#4584 為 sandbox，均延後至各產品維護。#4690、#4695 要求發布，fork 不發布。其餘為其他產品錯誤、功能與文件提案，未見要求修改本次 MCP client 或 NuGet 版本的項目。
- 共查 143 個分支 head，採用來源限 main，其他未合併分支不直接引入。PR 以各 head 與 main 的共同祖先為比較起點。下表列出比對證據，檔數後的括號為 fork 已有同路徑數，行數為增刪合計。摘要取 diff SHA-256 前十碼。除上述採用項外均不合入。

| 提交或 PR | 檔數（已有） | 行數 | 代表路徑 | 摘要 |
| --- | ---: | ---: | --- | --- |
| `#4561` | 11（11） | 35 | `examples/crewai-governed/README.md` | `6d1a007450` |
| `#4563` | 4（4） | 114 | `agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py` | `fee125193a` |
| `#4565` | 1（1） | 8 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `cac609872e` |
| `#4566` | 1（1） | 8 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `cfb1221a84` |
| `#4568` | 3（3） | 791 | `agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py` | `b721a445c3` |
| `#4570` | 3（3） | 142 | `agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py` | `a2ea268c5f` |
| `#4571` | 1（1） | 6 | `policy-engine/sdk/node/package-lock.json` | `88de822d0a` |
| `#4572` | 1（1） | 6 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `b9e1e5bb54` |
| `#4573` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `15e16de733` |
| `#4574` | 1（1） | 6 | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | `f1f9fc2011` |
| `#4575` | 1（1） | 2 | `agent-governance-python/agent-os/services/cloud-board/requirements.txt` | `71ef03bf48` |
| `#4576` | 1（1） | 574 | `agent-governance-python/agent-hypervisor/uv.lock` | `dda71bdf37` |
| `#4577` | 1（1） | 588 | `agent-governance-python/agent-hypervisor/uv.lock` | `fd0cb77afa` |
| `#4578` | 1（1） | 20 | `policy-engine/examples/coding_agent/app/Cargo.lock` | `176b93424d` |
| `#4579` | 1（1） | 8 | `docs/compliance/iso-42001-mapping.md` | `c2ef7513de` |
| `#4580` | 3（2） | 157 | `policy-engine/sdk/python/agent_control_specification/_client.py` | `ff63d8d8d8` |
| `#4581` | 6（6） | 377 | `agent-governance-python/agent-os/src/agent_os/credential_redactor.py` | `4cc1968f0c` |
| `#4586` | 3（3） | 26 | `agent-governance-python/agent-hypervisor/src/hypervisor/observability/prometheus_collector.py` | `326ca1ab5f` |
| `#4589` | 4（4） | 105 | `agent-governance-python/agent-hypervisor/src/hypervisor/observability/prometheus_collector.py` | `5f7456b43f` |
| `#4590` | 3（3） | 6 | `agent-governance-python/agent-os/Dockerfile` | `1d6542e4a2` |
| `#4591` | 2（2） | 6 | `agent-governance-rust/Cargo.lock` | `a4e13c0d46` |
| `#4592` | 2（2） | 37 | `agent-governance-rust/Cargo.lock` | `0ffb9bc3f8` |
| `#4593` | 1（1） | 2 | `agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj` | `4f0daf4a55` |
| `#4594` | 1（1） | 2 | `agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj` | `4f052f56fe` |
| `#4595` | 2（2） | 18 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `5cb0a8b7e5` |
| `#4596` | 6（6） | 1047 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `64d88ccee5` |
| `#4597` | 6（6） | 1065 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `830220bef0` |
| `#4598` | 6（6） | 12 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `9fd67bba1c` |
| `#4599` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `3a00930bf8` |
| `#4600` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `cf131f8f95` |
| `#4601` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `6744e41085` |
| `#4602` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `437c04988d` |
| `#4603` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `377bcab37d` |
| `#4604` | 1（1） | 2 | `agent-governance-python/agent-primitives/pyproject.toml` | `2bc8c09cb5` |
| `#4605` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `b47e33a4d1` |
| `#4606` | 3（3） | 93 | `agent-governance-python/agent-sre/src/agent_sre/incidents/runbook_executor.py` | `a2e2c5853d` |
| `#4607` | 5（5） | 241 | `agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py` | `a3ba143e33` |
| `#4608` | 3（2） | 212 | `agent-governance-python/agent-os/src/agent_os/credential_redactor.py` | `7a1c6dc4ba` |
| `#4610` | 3（3） | 38 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/agent_hibernation.py` | `8ce2961fc3` |
| `#4611` | 1（1） | 100 | `benchmarks/prompt-injection/harness/agt-rules-baseline/Cargo.lock` | `ad7e49057c` |
| `#4615` | 3（3） | 93 | `agent-governance-codex-cli/bin/agt-codex.mjs` | `3ff31bc43c` |
| `#4616` | 3（2） | 360 | `agent-governance-python/agent-os/modules/emk/emk/store.py` | `6bfee6d530` |
| `#4618` | 3（3） | 75 | `agent-governance-dotnet/src/AgentGovernance/Approvals/WebhookApprover.cs` | `226ab2a9af` |
| `#4619` | 1（1） | 69 | `docs/tutorials/08-opa-rego-cedar-policies.md` | `fd49a3b028` |
| `#4621` | 9（8） | 827 | `agent-governance-opencode/AGENTS.md` | `179e228a9a` |
| `#4624` | 3（3） | 53 | `agent-governance-python/agent-sandbox/src/agent_sandbox/docker_provider/provider.py` | `6739f20b6d` |
| `#4625` | 1（1） | 25 | `.github/copilot-instructions.md` | `183b02a6aa` |
| `#4626` | 5（5） | 271 | `agent-governance-python/agent-os/modules/mcp-kernel-server/src/mcp_kernel_server/server.py` | `841bc6017d` |
| `#4627` | 1（1） | 3 | `.github/workflows/dependency-review.yml` | `0c8ad0b863` |
| `#4628` | 2（2） | 82 | `scripts/ci/generate_workflows.py` | `46d48e0f89` |
| `#4629` | 1（1） | 6 | `.github/workflows/weekly-security-audit.yml` | `9beb76d638` |
| `#4630` | 2（1） | 45 | `agent-governance-codex-cli/bin/agt-codex.mjs` | `687480e95b` |
| `#4631` | 2（2） | 24 | `agent-governance-rust/Cargo.lock` | `f22a93f16f` |
| `#4632` | 2（2） | 14 | `agent-governance-rust/Cargo.lock` | `9825aa7f56` |
| `#4633` | 1（1） | 2 | `agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj` | `6c7897c592` |
| `#4634` | 1（1） | 2 | `agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj` | `c7cb68571e` |
| `#4635` | 6（6） | 189 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `2a77e7b6a7` |
| `#4636` | 6（6） | 1209 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `8677ab6e2b` |
| `#4637` | 1（1） | 2 | `agent-governance-dotnet/Directory.Build.props` | `2ed1c222c6` |
| `#4638` | 6（6） | 525 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `b3f501d1b6` |
| `#4639` | 6（6） | 22 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `cadb1a4c81` |
| `#4640` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `9234e9f203` |
| `#4641` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `8c6fc808c6` |
| `#4642` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `50e087a772` |
| `#4643` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `2d240063d1` |
| `#4644` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `c459dfab96` |
| `#4645` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `75aea77096` |
| `#4646` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `c23efa1ea6` |
| `#4647` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `fcc9c720ff` |
| `#4648` | 2（2） | 10 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `c30ea78303` |
| `#4649` | 1（1） | 6 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `192cbaca63` |
| `#4650` | 2（2） | 110 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `5c3087dcbb` |
| `#4651` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `a4ada3a3d2` |
| `#4652` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `73cb775b5a` |
| `#4653` | 1（1） | 377 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `72d853a473` |
| `#4656` | 4（2） | 1222 | `agent-governance-python/agent-mesh/src/agentmesh/governance/approval_protocol/__init__.py` | `5faf28f10f` |
| `#4657` | 3（3） | 19 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/agent_kernel.py` | `fa2a1eea31` |
| `#4659` | 57（39） | 4975 | `.github/workflows/ci.yml` | `a9b05193e8` |
| `#4661` | 3（3） | 22 | `agent-governance-python/agent-os/src/agent_os/event_bus.py` | `492cd33af3` |
| `#4663` | 6（6） | 98 | `agent-governance-python/agent-mesh/src/agentmesh/governance/policy.py` | `8f62113cd1` |
| `#4664` | 3（3） | 19 | `agent-governance-python/agent-sre/src/agent_sre/anomaly/detector.py` | `04b4fc8043` |
| `#4665` | 2（2） | 37 | `agent-governance-rust/Cargo.lock` | `430653e499` |
| `#4666` | 2（2） | 14 | `agent-governance-rust/Cargo.lock` | `77fa045bc0` |
| `#4667` | 2（2） | 10 | `agent-governance-rust/Cargo.lock` | `842dca4cc1` |
| `#4668` | 2（2） | 10 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `152c009723` |
| `#4669` | 5（5） | 10 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `32e127f071` |
| `#4670` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `717361a5fc` |
| `#4671` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `78be7699ac` |
| `#4672` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `ef6abc4e45` |
| `#4673` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `4ace0f257c` |
| `#4674` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `7b9bc6b0cb` |
| `#4675` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `271e9bdf37` |
| `#4676` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `f996fff7ff` |
| `#4677` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `c1a70f9cd1` |
| `#4678` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `b1aa801ff7` |
| `#4679` | 1（1） | 2 | `agent-governance-python/agent-primitives/pyproject.toml` | `ca93f48f0b` |
| `#4680` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `4021440d86` |
| `#4681` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `e33f2c5e9b` |
| `#4682` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `db6406c93f` |
| `#4683` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `ced5ee6920` |
| `#4684` | 1（1） | 6 | `policy-engine/sdk/node/package-lock.json` | `84de606665` |
| `#4685` | 5（5） | 135 | `agent-governance-python/agent-os/src/agent_os/integrations/openai_agents_sdk.py` | `417824c58f` |
| `#4687` | 4（4） | 239 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/agent_hibernation.py` | `dd89d45f0b` |
| `#4688` | 5（5） | 55 | `agent-governance-python/agent-os/src/agent_os/cli/__init__.py` | `10df0485d7` |
| `#4691` | 4（4） | 171 | `agent-governance-python/agent-compliance/src/agent_compliance/integrity.py` | `ba5e46eb91` |
| `#4692` | 1（1） | 20 | `agent-governance-rust/agentmesh-mcp/src/mcp/rate_limit.rs` | `08b2e154bf` |
| `#4694` | 7（1） | 346 | `examples/acs_versioned_metric/README.md` | `4119a00cf4` |
| `#4696` | 2（2） | 10 | `agent-governance-rust/Cargo.lock` | `fc8849d200` |
| `#4697` | 6（6） | 102 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `8f8796f700` |
| `#4698` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `c60e47c3da` |
| `#4699` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `574cc520b4` |
| `#4700` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `29875a6234` |
| `#4701` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `545469270c` |
| `#4702` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `b0c7386dee` |
| `#4703` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `75161a49f6` |
| `#4704` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `cd8c3a2e50` |
| `#4705` | 1（1） | 2 | `agent-governance-typescript/agent-os-vscode/package.json` | `9dee0ca12d` |
| `#4706` | 1（1） | 2 | `agent-governance-typescript/agent-os-vscode/package.json` | `7da405a561` |
| `#4707` | 1（1） | 6 | `agent-governance-typescript/package-lock.json` | `000196121c` |
| `#4708` | 1（1） | 6 | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | `1586df56a9` |
| `#4709` | 1（1） | 6 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `f0507209cf` |
| `#4710` | 3（3） | 111 | `agent-governance-typescript/src/cascade-containment.ts` | `0565269ff0` |
| `#4713` | 2（2） | 27 | `agent-governance-rust/agentmesh-mcp/src/mcp/signing.rs` | `88ee332c7d` |
| `#4714` | 5（4） | 222 | `agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py` | `70c21e0ffc` |
| `#4718` | 6（4） | 16 | `.github/linters/markdown-link-check.json` | `4c77403b93` |
| `#4719` | 4（4） | 849 | `agent-governance-typescript/src/context-poisoning.ts` | `53406e9841` |
| `#4726` | 1（1） | 12 | `docs/BENCHMARKS.md` | `dc8c1e7caa` |
| `#4727` | 3（2） | 223 | `policy-engine/docs/ifc-label-flow.md` | `5ff195254b` |
| `#4729` | 5（5） | 115 | `agent-governance-python/agent-os/src/agent_os/prompt_injection.py` | `36524efcda` |
| `#4730` | 12（10） | 6553 | `agent-governance-rust/agentmesh/README.md` | `6f2a1b896d` |
| `#4731` | 4（4） | 190 | `agent-governance-python/agent-rag-governance/README.md` | `9c49653f8a` |
| `#4733` | 4（3） | 604 | `agent-governance-python/agent-mesh/src/agentmesh/governance/annex_iv.py` | `16d6dcf0fd` |
| `#4735` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `a750e495a1` |
| `#4736` | 2（2） | 859 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `56eb6a637a` |
| `#4737` | 4（3） | 244 | `agent-governance-python/agent-mesh/src/agentmesh/identity/delegation.py` | `e80c3cb884` |
| `#4738` | 3（2） | 171 | `agent-governance-python/agent-mesh/src/agentmesh/governance/evidence_pipeline.py` | `61d4f2eb02` |
| `#4739` | 2（2） | 37 | `agent-governance-rust/Cargo.lock` | `843cc5b109` |
| `#4740` | 1（1） | 2 | `agent-governance-python/agent-os/Dockerfile.test` | `6f63ee9c0f` |
| `#4741` | 1（1） | 2 | `agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj` | `a50ba92084` |
| `#4742` | 2（2） | 18 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `9635112784` |
| `#4743` | 1（1） | 2 | `agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj` | `4ee05534b5` |
| `#4744` | 1（1） | 2 | `agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj` | `0963876141` |
| `#4745` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `d01af99b94` |
| `#4746` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `ff499f57c3` |
| `#4747` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `ab74332898` |
| `#4748` | 1（1） | 2 | `agent-governance-python/agent-marketplace/pyproject.toml` | `b45a74ff74` |
| `#4749` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `26a346be12` |
| `#4750` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `c0692ee839` |
| `#4751` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `3e4d729146` |
| `#4752` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `f7377d360d` |
| `#4753` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `e3023a49d5` |
| `#4754` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `e7a60b4df8` |
| `#4755` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `7eb95bfbf2` |
| `#4756` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `b17ef05bce` |
| `#4757` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `4ffa87fd53` |
| `#4758` | 5（4） | 512 | `agent-governance-python/agent-mesh/src/agentmesh/governance/approval_protocol/coordinator.py` | `d5da783493` |
| `#4759` | 3（3） | 59 | `agent-governance-python/agent-sre/src/agent_sre/accuracy_declaration.py` | `b08fd4fe62` |
| `#4760` | 1（1） | 207 | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | `09f41f0c68` |
| `#4763` | 3（3） | 98 | `agent-governance-python/agent-sre/src/agent_sre/replay/distributed.py` | `6b0332aecc` |
| `#4764` | 4（4） | 162 | `agent-governance-python/agent-compliance/src/agent_compliance/promotion.py` | `34071d473d` |
| `#4765` | 5（5） | 167 | `agent-governance-python/agent-mesh/src/agentmesh/marketplace/_marketplace_impl.py` | `de42757f4b` |
| `#4767` | 4（4） | 95 | `agent-governance-python/agent-sre/docs/api-reference.md` | `a4bd42acf6` |
| `#4769` | 1（1） | 2 | `examples/maf-integration/05-devops-deploy/dotnet/DevOpsGovernance.csproj` | `e7fffd1c8e` |
| `#4770` | 1（1） | 2 | `examples/maf-integration/03-healthcare/dotnet/HealthcareGovernance.csproj` | `cf483c141b` |
| `#4772` | 2（2） | 36 | `agent-governance-rust/Cargo.lock` | `8a44a1325d` |
| `#4773` | 1（1） | 2 | `agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj` | `226321d665` |
| `#4774` | 1（1） | 2 | `agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj` | `71d68a248a` |
| `#4775` | 1（1） | 2 | `agent-governance-dotnet/Directory.Build.props` | `be37597c00` |
| `#4776` | 6（6） | 162 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `d7cd7b0ae2` |
| `#4777` | 18（0） | 3200 | `enterprise-platform/backend/.env.example` | `377537be36` |
| `#4472` | 4（4） | 136 | `agent-governance-python/agent-sre/src/agent_sre/incidents/detector.py` | `638ba1b001` |
| `#4479` | 4（4） | 62 | `agent-governance-python/agent-sre/src/agent_sre/mcp/server.py` | `87a09c41ea` |
| `#4482` | 3（3） | 18 | `agent-governance-python/agent-os/docs/index.md` | `b3e69919dc` |
| `#4489` | 4（4） | 324 | `agent-governance-python/agent-mesh/src/agentmesh/governance/policy_evaluator.py` | `590a770253` |
| `#4490` | 1（1） | 35 | `.github/workflows/policy-validation.yml` | `d852ce9dc3` |
| `#4512` | 3（3） | 64 | `agent-governance-python/agent-sre/src/agent_sre/slo/spec.py` | `7ed2ed45b2` |
| `#4513` | 3（3） | 143 | `agent-governance-python/agent-sre/src/agent_sre/replay/engine.py` | `202643b54a` |
| `#4521` | 3（3） | 83 | `agent-governance-python/agent-rag-governance/src/agent_rag_governance/rate_limiter.py` | `1cc9d637c9` |
| `#4522` | 4（4） | 130 | `agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py` | `1adf0da992` |
| `#4523` | 3（3） | 239 | `agent-governance-python/agent-marketplace/src/agent_marketplace/installer.py` | `e181a6303e` |
| `#4524` | 2（2） | 55 | `agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py` | `34275ede1d` |
| `#4529` | 6（4） | 2452 | `agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py` | `4955c8f2c5` |
| `#4531` | 5（5） | 219 | `agent-governance-python/agent-mesh/src/agentmesh/governance/audit.py` | `32578387f6` |
| `#4532` | 3（3） | 113 | `agent-governance-python/agent-mesh/src/agentmesh/dashboard/api.py` | `3598d45800` |
| `#4533` | 3（3） | 61 | `agent-governance-python/agentmesh-integrations/openai-agents-trust/src/openai_agents_trust/audit.py` | `24c234c856` |
| `#4534` | 7（7） | 247 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/_limits.py` | `66f011034c` |
| `#4535` | 4（4） | 86 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/multimodal.py` | `c22644bc6a` |
| `#4536` | 3（3） | 130 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/policy_engine.py` | `ad5d305b67` |
| `#4537` | 4（4） | 100 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/lifecycle.py` | `36fae210a1` |
| `#4538` | 3（3） | 36 | `agent-governance-python/agent-sre/src/agent_sre/slo/indicators.py` | `6b2a98d96b` |
| `#4539` | 3（3） | 80 | `agent-governance-python/agent-sre/src/agent_sre/slo/objectives.py` | `f59e905412` |
| `#4540` | 2（2） | 13 | `agent-governance-python/agent-os/modules/control-plane/examples/getting_started.py` | `3e035ed349` |
| `998f6ac4` | 6（6） | 162 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `d7d86e7a1c` |
| `1189c977` | 1（1） | 2 | `agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj` | `ce03b6d607` |
| `c2e5be62` | 3（3） | 75 | `agent-governance-dotnet/src/AgentGovernance/Approvals/WebhookApprover.cs` | `230133a878` |
| `f6b9a921` | 1（1） | 207 | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | `2c078ef841` |
| `b455f4ea` | 2（2） | 55 | `agent-governance-python/agent-os/modules/control-plane/tests/test_sql_policy.py` | `828087e2f9` |
| `9a34cb44` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `447ce17dc5` |
| `12594331` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `8fc18a21dd` |
| `069b5bb6` | 1（1） | 2 | `agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj` | `d6db9fb672` |
| `226c1ee0` | 2（2） | 18 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `dc5f45547e` |
| `531d3c01` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `d14d35ccf3` |
| `65461197` | 1（1） | 123 | `.github/workflows/ci.yml` | `cb7870379a` |
| `111d50d4` | 3（3） | 192 | `docs/compliance/atf-conformance-assessment.md` | `71794ad1fb` |
| `26f0135c` | 1（0） | 49 | `docs/dependency-audits/2026-09-07-security-js-yaml-4.3.2.md` | `b5e3a86642` |
| `9702fd57` | 3（3） | 93 | `agent-governance-python/agent-sre/src/agent_sre/incidents/runbook_executor.py` | `a4d2404e64` |
| `4545eb14` | 6（4） | 16 | `.github/linters/markdown-link-check.json` | `df11ceb114` |
| `1656992c` | 6（4） | 2452 | `agent-governance-python/agent-mesh/src/agentmesh/integrations/mcp/__init__.py` | `82599a8f74` |
| `8cad9d8d` | 2（2） | 27 | `agent-governance-rust/agentmesh-mcp/src/mcp/signing.rs` | `fa150ebe1d` |
| `c80f7654` | 4（4） | 114 | `agent-governance-python/agent-sandbox/src/agent_sandbox/aca_sandbox_provider/aca_sandbox_provider.py` | `db2d11c08f` |
| `c4c1556c` | 3（3） | 22 | `agent-governance-python/agent-os/src/agent_os/event_bus.py` | `5ba04ac762` |
| `430d0c5d` | 3（3） | 19 | `agent-governance-python/agent-os/modules/control-plane/src/agent_control_plane/agent_kernel.py` | `dd9a652323` |
| `ed846af7` | 1（1） | 10 | `.github/workflows/sync-atr-community-rules.yml` | `0825a83acd` |
| `16449a79` | 1（1） | 6 | `agent-governance-python/agent-rag-governance/src/agent_rag_governance/rate_limiter.py` | `3701be1a39` |
| `9269aed0` | 5（5） | 55 | `agent-governance-python/agent-os/src/agent_os/cli/__init__.py` | `b693ab8458` |
| `a90af02c` | 1（1） | 6 | `.github/workflows/weekly-security-audit.yml` | `33acac127f` |
| `992a268b` | 2（2） | 82 | `scripts/ci/generate_workflows.py` | `1ff7e8cd09` |
| `1e2b01f0` | 1（1） | 3 | `.github/workflows/dependency-review.yml` | `3cea7c8ec7` |
| `f16e2842` | 3（3） | 142 | `agent-governance-python/agent-sandbox/src/agent_sandbox/hyperlight_provider/config.py` | `4436f1cacb` |
| `0c96b391` | 3（3） | 76 | `agent-governance-python/agent-marketplace/src/agent_marketplace/schema_adapters.py` | `417db0f93f` |
| `2aa646a0` | 4（4） | 324 | `agent-governance-python/agent-mesh/src/agentmesh/governance/policy_evaluator.py` | `23a0a129f2` |
| `61644568` | 3（3） | 18 | `agent-governance-typescript/src/protocol-facets.ts` | `4d4e267aa2` |
| `1ab77fad` | 2（2） | 23 | `agent-governance-python/agent-os/src/agent_os/integrations/token_budget.py` | `e36cb8ddca` |
| `f0389246` | 2（2） | 35 | `agent-governance-python/agent-os/src/agent_os/mcp_security.py` | `22c5033f9e` |
| `49bf7eed` | 2（2） | 35 | `agent-governance-golang/packages/agentmesh/identity.go` | `2f6ce8d1f7` |
| `f481a192` | 2（2） | 72 | `agent-governance-golang/packages/agentmesh/policy.go` | `03c8f25ccb` |
| `26ece697` | 11（11） | 430 | `agent-governance-python/agt-policies/tests/test_e2e_entry_paths.py` | `30e08bc8e1` |
| `7771f7c0` | 2（2） | 78 | `agent-governance-golang/packages/agentmesh/sandbox.go` | `e96a0c3d43` |
| `5eb00a11` | 2（2） | 40 | `agent-governance-typescript/src/context-poisoning.ts` | `d9f156022f` |
| `6ecb1f88` | 2（2） | 7 | `agent-governance-typescript/src/oci-manifest.ts` | `29b9dbf597` |
| `2a3d2529` | 1（1） | 6 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `211b7ef99f` |
| `e2a43e83` | 1（1） | 6 | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | `20b316d0dd` |
| `bac9552f` | 1（1） | 6 | `agent-governance-typescript/package-lock.json` | `43445f53b2` |
| `60f836dd` | 1（1） | 2 | `agent-governance-typescript/agent-os-vscode/package.json` | `a542b15762` |
| `d5478fc0` | 6（6） | 102 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `385866daee` |
| `50508795` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `1c240f4322` |
| `d0d309f3` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `e7d3099529` |
| `83c29fee` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `e6c8fd951c` |
| `0468dfc8` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `62d65f1bd3` |
| `0f1fbb30` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `698fb81920` |
| `54bc4b02` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `292ca8256b` |
| `2a969156` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `5d1c2fe0dc` |
| `941c417a` | 2（2） | 10 | `agent-governance-rust/Cargo.lock` | `2b8eb94515` |
| `3483c7f1` | 5（5） | 135 | `agent-governance-python/agent-os/src/agent_os/integrations/openai_agents_sdk.py` | `89191dbace` |
| `fcb9590f` | 1（1） | 6 | `policy-engine/sdk/node/package-lock.json` | `119858e649` |
| `9128dadf` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `d8c2e52f85` |
| `dbc587a1` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `66f38891f0` |
| `dbc32c3f` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `d8e589078c` |
| `a68d8cd7` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `5f45e9ad76` |
| `585856a8` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `15bc066089` |
| `7a48dfe8` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `4ee86daf46` |
| `c1b79213` | 1（1） | 2 | `agent-governance-python/agent-primitives/pyproject.toml` | `b469c8bb2e` |
| `555c2ec0` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `bf79f39a42` |
| `af1d7eec` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `d1fd8f1fdd` |
| `a24fd648` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `0c62f7c265` |
| `35e238f5` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `d6863d1b20` |
| `ba2efdc2` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `5a8b74ba69` |
| `80b9edf5` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `93e362e928` |
| `b51baea7` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `d6373e4c84` |
| `191a7e53` | 5（5） | 10 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `92c348db11` |
| `8d6f042d` | 2（2） | 10 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `bd3c65ecb1` |
| `d52e0f25` | 2（2） | 10 | `agent-governance-rust/Cargo.lock` | `2690f5cf97` |
| `dd1eb9a1` | 2（2） | 14 | `agent-governance-rust/Cargo.lock` | `5676c34976` |
| `f32b7b9e` | 23（22） | 904 | `policy-engine/integrations/mcp/Cargo.toml` | `a0ce94c4bf` |
| `3233be23` | 2（2） | 110 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `0762433635` |
| `a32c2f4f` | 1（1） | 377 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `28eacd7fb2` |
| `405048d9` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `471f4d2768` |
| `650f9f15` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `114b49025f` |
| `167a916b` | 1（1） | 6 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `cd32d6a25b` |
| `71637daa` | 2（2） | 10 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `e671d87d63` |
| `30d6cd6d` | 1（1） | 2 | `agent-governance-python/agent-os/pyproject.toml` | `861435c1be` |
| `a07fb20f` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `a62ffd6612` |
| `0ee0f67d` | 2（2） | 14 | `agent-governance-rust/Cargo.lock` | `97028cc960` |
| `bf76c0e3` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `1e90dd79e7` |
| `58c02a72` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `82990cebe7` |
| `27cb7f00` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `14d5a89ab9` |
| `4ed8c04f` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `2df3e7037d` |
| `c77d6fd5` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `6416c9571e` |
| `588c6391` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `4a1d220045` |
| `780b2b0a` | 6（6） | 22 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `a5b1e3700a` |
| `02c5fe51` | 6（6） | 189 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `6fbcc1cc77` |
| `a95ef06c` | 1（1） | 2 | `agent-governance-dotnet/tests/AgentGovernance.Tests/AgentGovernance.Tests.csproj` | `9f84128918` |
| `2c7b76d4` | 2（2） | 24 | `agent-governance-rust/Cargo.lock` | `c3870ef39e` |
| `f85abe1f` | 1（1） | 100 | `benchmarks/prompt-injection/harness/agt-rules-baseline/Cargo.lock` | `89270df7da` |
| `3528751a` | 1（1） | 2 | `agent-governance-python/agent-mesh/pyproject.toml` | `a088e7f2c5` |
| `d4ae0cdf` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `dcb9207017` |
| `fad565b1` | 6（6） | 1065 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `06d78b9d9f` |
| `e68d738e` | 2（2） | 18 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `07d971f255` |
| `b4e6dd53` | 1（1） | 2 | `agent-governance-python/agent-sre/pyproject.toml` | `5751265cee` |
| `68042405` | 1（1） | 2 | `agent-governance-python/agent-primitives/pyproject.toml` | `3a4d5d21b2` |
| `95a66a64` | 1（1） | 2 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `7f8577351f` |
| `5ea9ea0a` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `a18b32a9a6` |
| `bf0a96d2` | 1（1） | 2 | `agent-governance-python/agent-compliance/pyproject.toml` | `652affa846` |
| `f6185e59` | 6（6） | 12 | `agent-governance-python/agent-hypervisor/pyproject.toml` | `b2d616d6bd` |
| `747dac4d` | 6（6） | 1047 | `agent-governance-python/agent-os/extensions/copilot/package-lock.json` | `3597498402` |
| `9219d015` | 1（1） | 2 | `agent-governance-dotnet/src/AgentGovernance.Extensions.ModelContextProtocol/AgentGovernance.Extensions.ModelContextProtocol.csproj` | `6445422254` |
| `e53b0320` | 1（1） | 2 | `agent-governance-dotnet/src/AgentGovernance.Extensions.Microsoft.Agents/AgentGovernance.Extensions.Microsoft.Agents.csproj` | `bde58b05e4` |
| `5bcf1daa` | 1（1） | 20 | `policy-engine/examples/coding_agent/app/Cargo.lock` | `2e6673fa2a` |
| `678070ab` | 1（1） | 2 | `agent-governance-python/agent-os/services/cloud-board/requirements.txt` | `9e83c94e9c` |
| `dffd8480` | 1（1） | 2 | `agent-governance-python/agent-os/services/cloud-board/requirements.txt` | `fbbd292367` |
| `c8939518` | 1（1） | 1 | `CHANGELOG.md` | `70bdbe6b8d` |
| `c3342ce2` | 1（1） | 6 | `agent-governance-python/agentmesh-integrations/mastra-agentmesh/package-lock.json` | `0a755bf131` |
| `66b78a1e` | 1（1） | 6 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `2b96377def` |
| `9b9431fa` | 1（1） | 6 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `9df055ef30` |
| `47d95862` | 1（1） | 6 | `policy-engine/sdk/node/package-lock.json` | `89b2fb68d7` |
| `c3596c83` | 1（1） | 8 | `agent-governance-python/agent-os/extensions/mcp-server/package-lock.json` | `1e151443d6` |
| `19a1a5b7` | 1（1） | 8 | `agent-governance-python/agent-mesh/packages/mcp-proxy/package-lock.json` | `5a4e22f74b` |
| `b9a7b08e` | 135（130） | 614 | `.github/copilot-instructions.md` | `a81863a424` |
| `bc83c555` | 8（8） | 420 | `docs/tutorials/55-agent-control-specification.md` | `8c7efc1289` |

## 2026-12-25 套件告警：pypdf、axios、hono

- `caas` 的 `pypdf` 由 6.21.4 升到 7.4.2（`pyproject.toml` 範圍改為 `>=7.2.0,<8.0`，鎖定檔換上新雜湊）。6.x 沒有 GHSA-vxwm-8m4v-3m2w 的修正版。`caas` 只用到 `PdfReader` 與 `extract_text()`，以 7.4.2 實際解析一份 PDF 通過；`caas` 要求 Python 3.11 以上，符合 7.x 的需求。取代 PR 71。
- `agent-os-vscode` 的 `axios` 由 1.20.0 升到 1.22.0。1.23.0 發布才三天，先不採用。
- `mcp-server`、`mastra-agentmesh`、`policy-engine/sdk/node` 的鎖定檔更新 `hono`。
- 重新評估：`pypdf` 出 8.x，或上游改動這些宣告時。

## 2026-12-26 上游增量：3 個 commit、PR #4778–#4790、issue #4782–#4787

- **PR #4783（未合併）例外移植**，對應 issue #4782：`PolicyEngine.evaluate` 遇到 Cedar 評估器出錯時會跳過它，改用 `default_action`；預設允許的 YAML 政策因此放行 Cedar 明文禁止的動作。沒裝 `cedarpy` 也沒有 `cedar` CLI 時，每次呼叫都會發生。屬於政策失效放行，不等上游合併；改成拒絕並寫出原因，與 Rego 分支一致。上游若以別的方式修正，改收上游版本。
- commit `1686cd3`、`7fccba7`、`fff735d`（axios、hono 升版，#4779–#4781）與 PR #4778（pypdf）、#4790（axios）：已涵蓋，本 fork 2026-12-25 已升到相同或更新的版本。
- PR #4789（`Retry-After` 改整數秒）：延後，等上游合併。PR #4784（一次改六件不相關的事、加自動改版 workflow）：不採用。
- PR #4788 與 issue #4787（歐盟 AI 法案條號）：文件，等上游合併。issue #4786：功能提案。

水位：commit `fff735d1c5ca1b9e8d6b954ff909466e76980f53`；PR `#4790`；issue `#4787`。

## 2026-12-26 補上本 fork 自己的程式碼掃描

- **問題**：上游的 `codeql.yml` 只在上游 repo 執行，本 fork 停用它之後沒有替代，掃描結果一直是「沒有分析」。沒有警示不代表沒有問題。
- **決定**：新增 `fork-codeql.yml`，每週日掃 Python、JavaScript／TypeScript 與 GitHub Actions，也可手動執行。不綁推送，控制 Actions 用量。
- **不掃**：測試檔（只在開發時執行）；C#、Go、Rust 本 fork 沒有自己的改動，先不加。
- **重新評估**：本 fork 開始改 C#、Go 或 Rust，或每週掃描耗時明顯增加時。

### 第一次掃描的 6 筆結果

- **修正 3 筆（`iatp/telemetry`）**：請求標頭 `X-Agent-Trace-ID` 直接變成日誌檔名，傳入 `../` 就能把紀錄寫到日誌資料夾外，也能讀到外面的 `.jsonl`。現在一般編號照舊；其他編號改用雜湊當檔名，仍會留下紀錄，不會因為編號怪異就跳過稽核。上游到 2026-12-26 還沒修；上游修正後改用上游版本。
- **誤報 `audit.ts`**：SHA-256 用來串接稽核紀錄，不是存密碼，上游原始碼也已註明。
- **誤報 `policy-validator.ts`**：只檢查規則能不能編譯，沒有拿來比對文字。
- **接受 `prompt_injection.py`**：樣式來自內建清單與管理者的設定檔，不是來自受檢查的文字。

## 2026-12-26：上游 issue #4791

提案讓一次人工核准涵蓋一組已審查的動作。只是徵求意見，沒有程式；等上游定案。

## 2026-12-28：Dependabot 版本更新改每月

GitHub 會因 Actions 用量停用整個 fork（近期已有數個 fork 遇到），所以要減少例行更新的次數。

本 fork 是用量最高的一個：兩週 253 次，其中 83 次由 PR 觸發，主要是 Dependabot。7 個生態系由每週改每月；安全更新不受排程影響，仍即時。

**還原**：把 `interval` 改回 `weekly`。

## 2026-12-29：上游 PR #4792、#4794、#4795 與 issue #4793

- **#4792、#4795（axios 升到 1.22.0）**：不用採用。本版兩處 `package.json` 已經是 1.22.0。
- **#4793、#4794（合規對照表引用了錯的條文編號）**：延後。只改文件裡的 SOC 2 等條文編號，不影響程式；提案者也說其餘部分要等上游維護者決定。

**重審條件**：#4794 合併，或維護者要拿這些對照表給別人看。

## 2026-12-31：`minimatch` 升到 11.0.25（#404～#406）

`minimatch` 11.0.0～11.0.24 編譯特製的比對樣式時會耗盡 CPU（GHSA-p9q2-3w37-w9wr，中）。三個 npm 套件的 `overrides` 由 11.0.12 改為 11.0.25，`@isaacs/nonrecursive-glob-match` 由 1.1.0 改為 1.1.13，這是 11.0.25 接受的最低版本。版本是自己釘住的，Dependabot 更新不了。

- `test-exclude` 用的 3.1.5 不動，理由同 2026-11-07。
- 守門測試的下限同步提高到 11.0.25。
- 驗證：三個套件 `npm ci`、build、lint、test 通過，copilot 另跑 `jest --coverage`；CI 用的 npm 10.9.9 也能安裝。

**移除條件**：上層套件自己要求 11.0.25 以上時，刪掉對應的 `overrides`。

## 2027-01-01 七份鎖檔的 YAML 解析器與 Copilot 的 Jest 依賴

Dependabot #411 至 #417 涉及 `js-yaml`。五個 CLI 既有的覆寫升到 4.3.3。MCP proxy 的既有範圍已接受修補版，只更新鎖檔。Copilot 僅覆寫 `@istanbuljs/load-nyc-config` 的解析器，同步更新實際安裝版本的測試。

#418、#419 涉及 Copilot 測試工具。只替 `@jest/reporters`、`jest-config` 和 `jest-runtime` 指定 `glob` 15.0.14。配套使用 `minimatch` 11.0.26，維持 `@isaacs/nonrecursive-glob-match` 1.1.13，並更新兩條 `semver` 至 6.3.2 與 7.8.6。`test-exclude` 仍需 `glob` 7.2.3 與 `minimatch` 3.1.5 的函式介面，保留範圍限定的例外，以 `jest --coverage` 驗證。

上層依賴原生接受修補版、乾淨安裝和覆蓋率測試通過後，移除對應覆寫。詳見 [Windows 驗證](../../REVIEW.md)。

## 2027-01-02 Windows 的 VS Code 本機封裝

- 原始識別碼 `@microsoft/agent-os-vscode` 受依賴混淆檢查保護，直接交給 `vsce` 又會被拒絕。僅在暫存區改用 `sanhsien-local.agent-os-vscode`，移除發行指令，保留版本、作者、來源和 MIT 授權。本機封裝不安裝、不上架。
- 感謝 Microsoft 的 [Agent Governance Toolkit](https://github.com/microsoft/agent-governance-toolkit) 與 [VS Code](https://github.com/microsoft/vscode)（MIT）。沿用外掛與 [VS Code 導覽媒體的相對路徑規則](https://github.com/microsoft/vscode/blob/main/src/vs/workbench/contrib/welcomeGettingStarted/browser/gettingStartedService.ts)，另寫四份 Markdown、建置工具及驗證。採用 [vscode-test](https://github.com/microsoft/vscode-test)（MIT）的下載函式，測試以獨立使用者資料和外掛目錄啟動 VS Code，保留預設安全設定。
- 側欄改版後沿用共用記錄器。移除兩個未顯示卻持續更新的舊樹狀檢視，接回面板焦點指令與新的稽核分頁。空白測試視窗不改寫唯讀的工作區屬性。Windows 連接埠測試請系統選擇可用埠，再驗證占用及搜尋行為。
