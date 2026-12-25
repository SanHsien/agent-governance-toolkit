# 上游維護

## Remote

- Fork：`origin` → `https://github.com/SanHsien/agent-governance-toolkit.git`（預設分支 `main`）
- 原作者：`upstream` → `https://github.com/microsoft/agent-governance-toolkit.git`（預設分支 `main`）
- 追蹤分支：`main`

## 檢查新提交

```powershell
git fetch upstream main
python tools\check_upstream_updates.py --strict
```

工具以 `tools/upstream_baseline.json` 的 `reviewed_through` 為起點，列出所有未審查提交。
有新提交或檢查失敗時，`--strict` 回傳非零；排程 workflow 也會因此明確失敗。

CI 沒有 `upstream` remote，所以 baseline 的 `repo` 寫完整 clone URL，不要寫遠端短名。

## 審查清冊

每次只做一次批次審查：

1. 讀 commit 主旨與變更檔案（open PR 必須讀 diff，禁止只憑標題結案）。
2. 判斷是否與 README overlay、Windows gate、發佈閘門或測試衝突。
3. 可直接同步的提交用 merge；只需要部分修正時 cherry-pick 或最小重做。
4. 跑 `pwsh -NoProfile -File tools\dev_check.ps1`。
5. 在 `docs/fork/DECISIONS.md` 記錄採用／略過理由。
6. 驗證完成後才把 baseline 推進到已審查的完整 40 字元 SHA。

Baseline 代表「已審查」，不代表「全部已合併」。

**四個面向都要看，不是只看 commit**：commit、open PR、open issue、上游分支。每個面向各記一個
水位（`reviewed_through`／`reviewed_pr_through`／`reviewed_issue_through`，分支記 head SHA），
下次只看更大的編號或變動過的 head。

**判準是證據，不是分類。** 結論要寫得可查證：diff 動了哪些檔案、本 fork 對應的檔案實際長什麼樣，以及**觸發條件**。

README 衝突的解法：保留頂部 fork overlay，把上游新英文內容留在 `README.md` 其餘段落。workflow 衝突時保留官方-repo-only guard。`docker-compose.yml` 與 OpenClaw demo Compose 衝突時保留本線 `127.0.0.1` 埠綁定。

## 2026-08-28：fork 起點

本 fork 自上游 `main` `46463ef8689433817fcc0c582a7881f515d4df15`
（`fix: enforce signed http trust verification (#3813)`）建立。此 SHA 設為第一個 `reviewed_through`。
之後的上游 commit 才需要進入審查清冊。

## 2026-08-28：上游 PR、issue、分支盤點

建立 fork 時**不引用**任何尚未進入 `main` 的 PR。本線第一個提交只加維護骨架。

當時 GitHub 上最新 issue 編號為 **#3836**，最新 PR 編號為 **#3845**。之後只看更大的編號，以及 baseline 之後的 commit。

未合併 PR 仍屬上游產品線（Claude Code 政策 preamble、spell-check 等）。要採用時必須讀完整 diff，不能只看標題。

### 分支

`gh repo clone` 會把上游 `main` 收成 `upstream/main`。本線只維護 `origin/main`。其他上游分支不追，除非審查清冊明確採用。

### 水位

- PR：已看到 **#3931**
- issue：已看到 **#3930**
- 記在 `tools/upstream_baseline.json`

## 2026-09-12：上游同步與第二輪盤點

- Commit 水位推進至 `0533ceaf6c5b0975bfc71bff42f6ccd2d34c8adf`（`0533cea`，`chore(deps-dev): Bump hono in /policy-engine/sdk/node (#3917)`）。已完成 41 個上游提交之合併。
- 採用 Open PR：
  - `#3913`（Windows OPA `--stdin-input`，修復 Issue #3912）
  - `#3916`（`audit_file` 落地修復，修復 Issue #3915）
  - `#3924`（PolicyRule `contains`/`startswith`/`endswith` 運算子支援）
  - `#3853`（秘鑰後綴遮蔽安全性修復，修復 Issue #3494）
- 水位更新：
  - Commit：`0533cea`
  - PR：已看到 **#3931**
  - Issue：已看到 **#3930**

## 2026-09-30：第三輪審查

- 逐筆研判記錄於 [`DECISIONS.md`](DECISIONS.md)。採用 `#4157`；其餘安全修正記為 adoption pending（本機無法驗證）。
- 水位更新：
  - Commit：`9f2512f`（`9f2512f3c70fc907fa7ddb41caea19aba046af84`）
  - PR：已看到 **#4197**
  - Issue：已看到 **#4178**


## 2026-10-06：整樹同步至 `c3e8229d`

- 橋接 commit（`git merge -s ours --allow-unrelated-histories 0533cea`）加 `git merge upstream/main`，三方 base 為 `0533cea`，共 296 個上游 commit；30 個衝突檔的逐檔解決表、保留的 fork 差異與驗證證據記錄於 [`DECISIONS.md`](DECISIONS.md)（2026-10-06 條目）。
- 最終分支 `sync/upstream-c3e8229d` 是單一 commit，父為 fork `main`（`40efdf19`）。
- 這次不是逐筆審查：維護者授權整樹採用。2026-09-30 記為 adoption pending 的項目隨整樹進來。
- 水位更新：
  - Commit：`c3e8229d`（`c3e8229dfb19c697468cfb790495d7174ef8bc45`）
  - PR：**不推進**，維持 **#4197**（本輪沒有逐筆讀 #4197 以後的 PR）
  - Issue：**不推進**，維持 **#4178**
- 新上游 workflow 檢查：`redteam-benchmark.yml` 已加官方 repo 閘門；上游刪除 `auto-merge-dependabot.yml`，本 fork 跟著刪除。

## 2026-10-24：第四輪審查，套用至 `70a4ab8e`

- 範圍：`c3e8229d..70a4ab8e` 的 128 個 commit、195 個 PR、24 個 issue。逐項結論與證據見 `DECISIONS.md` 同日段落。
- 方法：fork 歷史與上游無共同祖先（`git merge` 需橋接 commit），本輪改以 `git diff c3e8229d upstream/main | git apply --3way --index` 整批套用，依賴衝突檔與 `README.md` 取 fork 側，TypeScript 7 遷移還原延後，再另外移植 14 個上游 open 修正 PR。
- 水位更新：
  - Commit：`70a4ab8e`（`70a4ab8e8a0434f481ba85a52ccf988a0572ceeb`）
  - PR：4197 → 4421
  - Issue：4178 → 4400


## 2026-10-26：補審兩個 commit 與 PR #4427、issue #4426，水位推進至 `46b370e7`

- 範圍：`70a4ab8e..46b370e7` 的 2 個 commit（`6dc2093e`、`46b370e7`）、PR #4427、issue #4426。逐項結論與證據見 `DECISIONS.md` 同日「補」段落。
- 結果：`6dc2093e` 的程式與測試早已以 open PR #4418 形式在 fork，僅補規格文件；`46b370e7`（`--sync-registry`）不採用，因 fork 的 `generate_workflows.py --check` 已因手加閘門而紅，且其 4 個符號連結測試在 Windows 無權限環境直接 `OSError`；PR #4427 不採用；issue #4426 列 WATCH。
- 水位更新：
  - Commit：`46b370e7`（`46b370e77b7c13569d7525e337e31a9d3216c0b9`）
  - PR：4423 → 4427
  - Issue：4425 → 4426

## 2026-10-28：第五輪審查，水位推進至 `9bfdd5f4`

- 範圍：`46b370e7..9bfdd5f4` 的 37 個 commit、PR #4428–#4467（40 個）、0 個新 issue。逐項結論與證據見 `DECISIONS.md` 同日段落。
- 結果：採用 #4460、#4419（取上游版本，含規格文件）、#4422 補註解與測試、#4461（上游尚未合併的 open PR，移植程式與測試）；#4409 早已與上游相同；#4428 記為 adoption pending（本機無法建出 `_native` 驗證）；33 個 Dependabot commit 沿用 fork 自跑 Dependabot；#4464 已關閉未合併，不收。
- 水位更新：
  - Commit：`9bfdd5f4`（`9bfdd5f4ade7998ca3f0068e7b88764eab132911`）
  - PR：4427 → 4467
  - Issue：4426（不變）

## 2026-11-02：第六輪審查，水位推進至 `d1d0ccea`

- 範圍：`9bfdd5f4..d1d0ccea` 的 9 個 commit、PR #4468–#4492（23 個）、issue #4481、#4485。逐項結論與證據見 `DECISIONS.md` 同日段落。
- 結果：已合併的 8 個 PR 中取上游版本 7 個（#4480 未取）：#4468、#4469、#4470、#4473、#4474、#4475、#4476 取上游版本，#4461 已與上游相同；移植 10 個 open PR：#4472、#4477（僅 reconciler 部分）、#4478、#4479、#4483、#4484、#4487、#4488、#4491、#4492（#4489 先移植後因上游審查指出重開 ReDoS 而撤回，記為 WATCH），另採用文件連結修正 #4482；#4480（Rego）與 #4486（TypeScript）記為 adoption pending（本機無 `opa`、無 TypeScript 測試環境）；#4471（已關閉）與 #4490（CI）不收；issue #4481、#4485 列 WATCH。
- 水位更新：
  - Commit：`d1d0ccea`（`d1d0ccea5f1cfd7ae41dda05b0b791f95739c8c1`）
  - PR：4467 → 4492
  - Issue：4426 → 4485

## 2026-11-10：第七輪審查，水位推進至 `48f04e5a`

- 範圍：`d1d0ccea..48f04e5a` 的 31 個 commit、PR #4493–#4540（45 個）、issue #4527、#4528。逐項結論與證據見 `DECISIONS.md` 同日段落。
- 結果：22 個 Dependabot 依賴升版沿用 fork 自跑 Dependabot；9 個產品修正 commit 中 #4477 取上游合併版（`agent-discovery` 三個檔），其餘 7 個與上一輪移植的內容逐位元組相同，#4059（`fix!`，快照契約的鍵）記為 adoption pending（本機無 `opa`，且是破壞性契約變更）；移植 15 個 open 修正 PR（#4512、#4513、#4521、#4522、#4523、#4531–#4540）與 1 個測試 PR（#4524）；#4525（範例）、#4530（CI）不收；#4489、#4486、#4529 與 issue #4527、#4528 列 WATCH。
- 水位更新：
  - Commit：`48f04e5a`（`48f04e5ad1efd4f2e5692d4b67def2e0f99a6870`）
  - PR：4492 → 4540
  - Issue：4485 → 4528

## 2026-11-11：第八輪審查，水位推進至 `81a399b8`

- 範圍：`48f04e5a..81a399b8` 的 13 個 commit（全為依賴升版）、PR #4542–#4558（17 個）、issue #4559。逐項結論與證據見 `DECISIONS.md` 同日段落。
- 結果：依賴升版沿用 fork 自跑 Dependabot，不採用；採用 PR #4542（`agent-marketplace` 的 `plugin.json` author 物件，先紅後綠）與 #4531 新 head 的測試與型別註記；#4472、#4479、#4524 新 head 的內容已在 fork 內或為註解，維持採用；#4489 仍 CHANGES_REQUESTED 維持 WATCH；#4521–#4523 轉 draft、內容未變；#4543、#4544、#4554 不收；issue #4559 延後。
- 水位更新：
  - Commit：`81a399b8`（`81a399b82be359d3cb5e5024be6d7bcca764ba8e`）
  - PR：4540 → 4558
  - Issue：4528 → 4559

## 2026-12-23 上游審查

2026-12-26 已審至 fff735d1c5ca1b9e8d6b954ff909466e76980f53，PR #4790、issue #4787；例外移植未合併的 #4783（Cedar 評估器出錯時改為拒絕）。

前次審至 998f6ac4d66352aed63bd32a8582f70409027e08，PR #4777、issue #4771。採用 #4529，保留 fork 的驗證與撤銷規則。逐筆比對與採用範圍見 [決策紀錄](DECISIONS.md)。
